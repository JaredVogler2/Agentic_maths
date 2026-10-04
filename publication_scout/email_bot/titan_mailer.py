#!/usr/bin/env python3
"""Titan research mail transport.

Design goals:
- Send only explicitly queued research outreach/replies.
- Read only INBOX headers until a message proves it is a reply to a bot-sent thread.
- Fetch/store full body only for eligible replies.
- Never answer arbitrary inbound mail, bulk/list mail, or auto-generated replies.
- Keep Titan credentials only in environment variables (GitHub Actions secrets).

No third-party Python packages are required.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import email
import email.policy
import hashlib
import imaplib
import json
import os
import re
import shutil
import smtplib
import ssl
import sys
import time
from email.message import EmailMessage
from email.utils import format_datetime, getaddresses, parseaddr
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parent
SCOUT_ROOT = ROOT.parent
CONFIG_PATH = ROOT / "config.json"
STATE_PATH = ROOT / "state.json"
OUTBOX_PENDING = ROOT / "outbox" / "pending"
OUTBOX_SENT = ROOT / "outbox" / "sent"
INBOX_ELIGIBLE = ROOT / "inbox" / "eligible"
CONTACT_LEDGER = SCOUT_ROOT / "CONTACT_LEDGER.csv"
INDEX_JSON = SCOUT_ROOT / "index.json"

MSGID_RE = re.compile(r"<[^<>\s]+>")
UTC = dt.timezone.utc


def now_utc() -> dt.datetime:
    return dt.datetime.now(UTC)


def iso_now() -> str:
    return now_utc().replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def load_config() -> dict[str, Any]:
    return load_json(CONFIG_PATH, {})


def load_state() -> dict[str, Any]:
    state = load_json(
        STATE_PATH,
        {
            "schema_version": 1,
            "initialized": False,
            "last_inbox_uid": 0,
            "last_sync_utc": None,
            "outbound": {},
            "metrics": {"sent": 0, "eligible_inbound": 0, "ignored_inbound": 0},
        },
    )
    state.setdefault("outbound", {})
    state.setdefault("metrics", {"sent": 0, "eligible_inbound": 0, "ignored_inbound": 0})
    return state


def env_required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"missing required environment variable: {name}")
    return value


def enabled() -> bool:
    return os.environ.get("TITAN_EMAILER_ENABLED", "").strip().lower() in {"1", "true", "yes", "on"}


def titan_settings(config: dict[str, Any]) -> dict[str, Any]:
    return {
        "email": env_required("TITAN_EMAIL"),
        "password": env_required("TITAN_APP_PASSWORD"),
        "imap_host": os.environ.get("TITAN_IMAP_HOST") or config.get("imap_host", "imap.titan.email"),
        "imap_port": int(os.environ.get("TITAN_IMAP_PORT") or config.get("imap_port", 993)),
        "smtp_host": os.environ.get("TITAN_SMTP_HOST") or config.get("smtp_host", "smtp.titan.email"),
        "smtp_port": int(os.environ.get("TITAN_SMTP_PORT") or config.get("smtp_port", 465)),
    }


def normalize_msgid(value: str | None) -> str | None:
    if not value:
        return None
    m = MSGID_RE.search(value)
    return m.group(0).lower() if m else None


def extract_msgids(*values: str | None) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for value in values:
        if not value:
            continue
        for match in MSGID_RE.findall(value):
            norm = match.lower()
            if norm not in seen:
                seen.add(norm)
                out.append(norm)
    return out


def addr_list(values: Iterable[str]) -> list[str]:
    return sorted({addr.strip().lower() for _, addr in getaddresses(list(values)) if addr.strip()})


def single_from(msg: email.message.Message) -> str:
    return parseaddr(msg.get("From", ""))[1].strip().lower()


def is_automated_or_bulk(msg: email.message.Message) -> bool:
    auto = (msg.get("Auto-Submitted") or "").strip().lower()
    if auto and auto != "no":
        return True
    precedence = (msg.get("Precedence") or "").strip().lower()
    if precedence in {"bulk", "junk", "list"}:
        return True
    if msg.get("List-ID"):
        return True
    return False


def extract_text(msg: email.message.Message) -> str:
    if msg.is_multipart():
        plain: list[str] = []
        html: list[str] = []
        for part in msg.walk():
            disp = (part.get_content_disposition() or "").lower()
            if disp == "attachment":
                continue
            ctype = part.get_content_type()
            if ctype not in {"text/plain", "text/html"}:
                continue
            try:
                text = part.get_content()
            except Exception:
                payload = part.get_payload(decode=True) or b""
                charset = part.get_content_charset() or "utf-8"
                text = payload.decode(charset, errors="replace")
            if ctype == "text/plain":
                plain.append(str(text))
            else:
                html.append(str(text))
        if plain:
            return "\n".join(plain).strip()
        if html:
            return re.sub(r"<[^>]+>", " ", "\n".join(html)).strip()
        return ""
    try:
        return str(msg.get_content()).strip()
    except Exception:
        payload = msg.get_payload(decode=True) or b""
        return payload.decode(msg.get_content_charset() or "utf-8", errors="replace").strip()


def attachment_metadata(msg: email.message.Message) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for part in msg.walk():
        if part.get_content_disposition() != "attachment":
            continue
        payload = part.get_payload(decode=True) or b""
        out.append(
            {
                "filename": part.get_filename(),
                "content_type": part.get_content_type(),
                "size_bytes": len(payload),
                "stored": False,
            }
        )
    return out


def connect_imap(settings: dict[str, Any]) -> imaplib.IMAP4_SSL:
    conn = imaplib.IMAP4_SSL(settings["imap_host"], settings["imap_port"], ssl_context=ssl.create_default_context())
    conn.login(settings["email"], settings["password"])
    return conn


def sent_folder(conn: imaplib.IMAP4_SSL, config: dict[str, Any]) -> str:
    preferred = config.get("sent_folder")
    if preferred:
        typ, _ = conn.select(preferred, readonly=True)
        if typ == "OK":
            return preferred
    typ, lines = conn.list()
    if typ == "OK":
        for raw in lines or []:
            text = raw.decode(errors="replace") if isinstance(raw, bytes) else str(raw)
            if "\\Sent" in text:
                m = re.search(r'"([^\"]+)"\s*$', text)
                if m:
                    return m.group(1)
                return text.rsplit(" ", 1)[-1].strip('"')
    return "Sent"


def imap_uidnext(conn: imaplib.IMAP4_SSL, mailbox: str) -> int | None:
    typ, data = conn.status(mailbox, "(UIDNEXT)")
    if typ != "OK" or not data:
        return None
    text = data[0].decode(errors="replace") if isinstance(data[0], bytes) else str(data[0])
    m = re.search(r"UIDNEXT\s+(\d+)", text, re.I)
    return int(m.group(1)) if m else None


def search_sent_message_id(conn: imaplib.IMAP4_SSL, folder: str, message_id: str) -> bool:
    typ, _ = conn.select(folder, readonly=True)
    if typ != "OK":
        return False
    typ, data = conn.uid("search", None, "HEADER", "Message-ID", message_id)
    if typ != "OK" or not data:
        return False
    return bool(data[0].split())


def fetch_header(conn: imaplib.IMAP4_SSL, uid: int) -> bytes:
    fields = "MESSAGE-ID FROM TO CC SUBJECT IN-REPLY-TO REFERENCES AUTO-SUBMITTED PRECEDENCE LIST-ID DATE"
    typ, data = conn.uid("fetch", str(uid), f"(BODY.PEEK[HEADER.FIELDS ({fields})])")
    if typ != "OK":
        raise RuntimeError(f"failed to fetch headers for UID {uid}")
    for item in data or []:
        if isinstance(item, tuple) and isinstance(item[1], (bytes, bytearray)):
            return bytes(item[1])
    raise RuntimeError(f"no header payload for UID {uid}")


def fetch_full(conn: imaplib.IMAP4_SSL, uid: int) -> bytes:
    typ, data = conn.uid("fetch", str(uid), "(BODY.PEEK[])")
    if typ != "OK":
        raise RuntimeError(f"failed to fetch message UID {uid}")
    for item in data or []:
        if isinstance(item, tuple) and isinstance(item[1], (bytes, bytearray)):
            return bytes(item[1])
    raise RuntimeError(f"no message payload for UID {uid}")


def deterministic_message_id(queue_id: str, sender: str) -> str:
    domain = sender.split("@", 1)[1].lower() if "@" in sender else "titan.email"
    digest = hashlib.sha256(queue_id.encode("utf-8")).hexdigest()[:24]
    return f"<researchbot.{digest}@{domain}>"


def opportunity_is_review_ready(opportunity_id: str) -> bool:
    data = load_json(INDEX_JSON, [])
    return any(x.get("id") == opportunity_id and x.get("label") == "EXPERT_REVIEW_READY" for x in data)


def load_ledger() -> tuple[list[str], list[dict[str, str]]]:
    if not CONTACT_LEDGER.exists():
        return [], []
    with CONTACT_LEDGER.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def save_ledger(fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with CONTACT_LEDGER.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def ledger_row_for(rows: list[dict[str, str]], opportunity_id: str, address: str) -> dict[str, str] | None:
    addr = address.lower()
    for row in rows:
        if row.get("opportunity_id") == opportunity_id and row.get("public_contact", "").lower() == addr:
            return row
    return None


def parse_iso(value: str) -> dt.datetime | None:
    if not value:
        return None
    try:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def assert_contact_allowed(opportunity_id: str, recipient: str) -> dict[str, str] | None:
    _, rows = load_ledger()
    recipient = recipient.lower()
    for row in rows:
        if row.get("public_contact", "").lower() == recipient and row.get("do_not_contact", "").lower() in {"1", "true", "yes"}:
            raise RuntimeError(f"contact is marked do-not-contact: {recipient}")
    return ledger_row_for(rows, opportunity_id, recipient)


def enforce_initial_contact_limits(opportunity_id: str, recipient: str, config: dict[str, Any]) -> None:
    _, rows = load_ledger()
    recipient = recipient.lower()
    assert_contact_allowed(opportunity_id, recipient)

    per_result = sum(1 for r in rows if r.get("opportunity_id") == opportunity_id and r.get("first_contact_utc"))
    if per_result >= int(config.get("max_initial_contacts_per_opportunity", 5)):
        raise RuntimeError(f"initial-contact cap reached for {opportunity_id}")

    cutoff = now_utc() - dt.timedelta(days=int(config.get("cross_project_contact_window_days", 90)))
    recent = 0
    for r in rows:
        if r.get("public_contact", "").lower() != recipient:
            continue
        when = parse_iso(r.get("first_contact_utc", ""))
        if when and when >= cutoff:
            recent += 1
    if recent >= int(config.get("max_initial_contacts_per_person_in_window", 2)):
        raise RuntimeError(f"cross-project contact cap reached for {recipient}")


def update_ledger(item: dict[str, Any], recipient: str, message_id: str, kind: str) -> None:
    fieldnames, rows = load_ledger()
    if not fieldnames:
        return
    opp = str(item.get("opportunity_id", ""))
    row = ledger_row_for(rows, opp, recipient)
    now = iso_now()
    if row is None:
        contact = item.get("contact") or {}
        row = {k: "" for k in fieldnames}
        row.update(
            {
                "researcher_id": str(contact.get("researcher_id", "")),
                "name": str(contact.get("name", "")),
                "institution": str(contact.get("institution", "")),
                "public_contact": recipient,
                "field": str(contact.get("field", "")),
                "opportunity_id": opp,
                "package_version": str(item.get("package_version", "")),
                "status": "",
                "thread_id": message_id,
                "followups_sent": "0",
                "do_not_contact": "false",
                "notes": "",
            }
        )
        rows.append(row)
    if not row.get("first_contact_utc"):
        row["first_contact_utc"] = now
    row["last_contact_utc"] = now
    row["thread_id"] = row.get("thread_id") or message_id
    if kind == "initial":
        row["status"] = "initial_sent"
    elif kind == "followup":
        row["status"] = "followup_sent"
        row["followups_sent"] = str(int(row.get("followups_sent") or 0) + 1)
    else:
        row["status"] = "reply_sent"
    save_ledger(fieldnames, rows)


def validate_reply_item(item: dict[str, Any], state: dict[str, Any]) -> None:
    source = item.get("source_inbox_file")
    if not source:
        raise RuntimeError("reply queue item must name source_inbox_file")
    source_path = (ROOT / source).resolve()
    try:
        source_path.relative_to(ROOT.resolve())
    except ValueError:
        raise RuntimeError("source_inbox_file is outside email_bot")
    payload = load_json(source_path, {})
    if payload.get("eligibility") != "reply_to_tracked_outbound":
        raise RuntimeError("source inbox item is not thread-gate eligible")
    if payload.get("processing_status") != "queued_reply":
        raise RuntimeError("source inbox item must be marked queued_reply before transport")
    inbound_mid = normalize_msgid(payload.get("message_id"))
    if inbound_mid != normalize_msgid(item.get("in_reply_to")):
        raise RuntimeError("reply in_reply_to does not match eligible inbound message")
    matched = normalize_msgid(payload.get("matched_outbound_message_id"))
    if not matched or matched not in state.get("outbound", {}):
        raise RuntimeError("eligible inbound no longer maps to tracked outbound")
    prior = state["outbound"][matched]
    if str(prior.get("opportunity_id", "")) != str(item.get("opportunity_id", "")):
        raise RuntimeError("reply opportunity does not match the tracked outbound thread")
    sender = (payload.get("from_address") or "").lower()
    recipients = {x.lower() for x in item.get("to", [])}
    if recipients != {sender}:
        raise RuntimeError("reply recipient must be exactly the eligible inbound sender")
    if item.get("cc"):
        raise RuntimeError("automatic replies may not add CC recipients")
    assert_contact_allowed(str(item.get("opportunity_id", "")), sender)


def validate_followup_item(item: dict[str, Any], state: dict[str, Any], recipient: str) -> None:
    anchor = normalize_msgid(item.get("in_reply_to"))
    if not anchor or anchor not in state.get("outbound", {}):
        raise RuntimeError("follow-up must be anchored to a tracked outbound Message-ID")
    prior = state["outbound"][anchor]
    if str(prior.get("opportunity_id", "")) != str(item.get("opportunity_id", "")):
        raise RuntimeError("follow-up opportunity does not match tracked thread")
    prior_recipients = {x.lower() for x in (prior.get("to") or []) + (prior.get("cc") or [])}
    if recipient.lower() not in prior_recipients:
        raise RuntimeError("follow-up recipient was not a recipient on the tracked thread")


def compose_message(item: dict[str, Any], sender: str, message_id: str) -> EmailMessage:
    msg = EmailMessage(policy=email.policy.SMTP)
    msg["From"] = sender
    msg["To"] = ", ".join(item.get("to") or [])
    if item.get("cc"):
        msg["Cc"] = ", ".join(item["cc"])
    msg["Subject"] = str(item.get("subject", ""))
    msg["Date"] = format_datetime(now_utc())
    msg["Message-ID"] = message_id
    msg["Auto-Submitted"] = "no"
    msg["X-JV-Research-Outreach"] = "1"
    if item.get("opportunity_id"):
        msg["X-JV-Opportunity-ID"] = str(item["opportunity_id"])
    if item.get("in_reply_to"):
        msg["In-Reply-To"] = str(item["in_reply_to"])
    refs = extract_msgids(*(item.get("references") or []), item.get("in_reply_to"))
    if refs:
        msg["References"] = " ".join(refs)
    msg.set_content(str(item.get("body_text", "")))
    return msg


def send_one(item_path: Path, item: dict[str, Any], settings: dict[str, Any], config: dict[str, Any], state: dict[str, Any], imap: imaplib.IMAP4_SSL, sent_box: str) -> bool:
    kind = str(item.get("kind", "initial")).lower()
    opp = str(item.get("opportunity_id", ""))
    recipients = [x.strip().lower() for x in (item.get("to") or []) if x.strip()]
    if not recipients:
        raise RuntimeError(f"{item_path.name}: empty to list")
    if len(recipients) != 1:
        raise RuntimeError(f"{item_path.name}: research mail must have exactly one direct recipient")
    if kind in {"initial", "followup"} and not opportunity_is_review_ready(opp):
        raise RuntimeError(f"{item_path.name}: opportunity {opp} is not EXPERT_REVIEW_READY")
    if kind == "initial":
        for recipient in recipients:
            enforce_initial_contact_limits(opp, recipient, config)
    elif kind == "followup":
        for recipient in recipients:
            row = assert_contact_allowed(opp, recipient)
            if row is None:
                raise RuntimeError(f"follow-up has no prior contact ledger row: {recipient}")
            if int(row.get("followups_sent") or 0) >= int(config.get("max_followups_per_thread", 1)):
                raise RuntimeError(f"follow-up cap reached for {recipient}")
            first = parse_iso(row.get("first_contact_utc", ""))
            if first and now_utc() - first < dt.timedelta(days=int(config.get("followup_after_days", 8))):
                raise RuntimeError(f"follow-up is too early for {recipient}")
            validate_followup_item(item, state, recipient)
    elif kind == "reply":
        validate_reply_item(item, state)
    else:
        raise RuntimeError(f"unsupported outbound kind: {kind}")

    queue_id = str(item.get("id") or item_path.stem)
    message_id = normalize_msgid(item.get("message_id")) or deterministic_message_id(queue_id, settings["email"])
    if search_sent_message_id(imap, sent_box, message_id):
        already = True
    else:
        already = False
        msg = compose_message(item, settings["email"], message_id)
        context = ssl.create_default_context()
        if settings["smtp_port"] == 465:
            with smtplib.SMTP_SSL(settings["smtp_host"], settings["smtp_port"], context=context, timeout=45) as smtp:
                smtp.login(settings["email"], settings["password"])
                smtp.send_message(msg)
        else:
            with smtplib.SMTP(settings["smtp_host"], settings["smtp_port"], timeout=45) as smtp:
                smtp.ehlo()
                smtp.starttls(context=context)
                smtp.ehlo()
                smtp.login(settings["email"], settings["password"])
                smtp.send_message(msg)
        time.sleep(float(config.get("post_send_sent_sync_seconds", 1.0)))

    state["outbound"][message_id] = {
        "opportunity_id": opp,
        "to": recipients,
        "cc": [x.strip().lower() for x in (item.get("cc") or []) if x.strip()],
        "subject": str(item.get("subject", "")),
        "kind": kind,
        "sent_at_utc": iso_now(),
        "queue_id": queue_id,
    }
    for recipient in recipients:
        update_ledger(item, recipient, message_id, kind)
    if kind == "reply":
        source_path = (ROOT / str(item["source_inbox_file"])).resolve()
        source_payload = load_json(source_path, {})
        source_payload["processing_status"] = "sent_reply"
        source_payload["reply_message_id"] = message_id
        source_payload["replied_at_utc"] = iso_now()
        save_json(source_path, source_payload)
    OUTBOX_SENT.mkdir(parents=True, exist_ok=True)
    item["message_id"] = message_id
    item["transport_status"] = "already_present_in_sent" if already else "sent"
    item["transported_at_utc"] = iso_now()
    item_path.write_text(json.dumps(item, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    shutil.move(str(item_path), str(OUTBOX_SENT / item_path.name))
    state["metrics"]["sent"] = int(state["metrics"].get("sent", 0)) + (0 if already else 1)
    return not already


def send_pending(settings: dict[str, Any], config: dict[str, Any], state: dict[str, Any], imap: imaplib.IMAP4_SSL, sent_box: str) -> tuple[int, int]:
    OUTBOX_PENDING.mkdir(parents=True, exist_ok=True)
    sent = 0
    skipped = 0
    for item_path in sorted(OUTBOX_PENDING.glob("*.json")):
        item = load_json(item_path, {})
        try:
            did_send = send_one(item_path, item, settings, config, state, imap, sent_box)
            sent += 1 if did_send else 0
            skipped += 0 if did_send else 1
            save_json(STATE_PATH, state)
        except Exception as exc:
            print(f"BLOCKED outbound {item_path.name}: {exc}", file=sys.stderr)
    return sent, skipped


def inbound_is_thread_reply(header: email.message.Message, state: dict[str, Any], own_email: str) -> tuple[bool, str | None]:
    sender = single_from(header)
    if not sender or sender == own_email.lower():
        return False, None
    if is_automated_or_bulk(header):
        return False, None
    refs = extract_msgids(header.get("In-Reply-To"), header.get("References"))
    if not refs:
        return False, None
    outbound = state.get("outbound", {})
    for ref in reversed(refs):
        record = outbound.get(ref)
        if not record:
            continue
        prior_recipients = {x.lower() for x in (record.get("to") or []) + (record.get("cc") or [])}
        if sender in prior_recipients:
            return True, ref
    return False, None


def initial_uid_search(conn: imaplib.IMAP4_SSL, lookback_days: int) -> list[int]:
    since = (now_utc() - dt.timedelta(days=lookback_days)).strftime("%d-%b-%Y")
    typ, data = conn.uid("search", None, "SINCE", since)
    if typ != "OK" or not data:
        return []
    return [int(x) for x in data[0].split()]


def incremental_uid_search(conn: imaplib.IMAP4_SSL, last_uid: int) -> list[int]:
    typ, data = conn.uid("search", None, "UID", f"{last_uid + 1}:*")
    if typ != "OK" or not data:
        return []
    return [int(x) for x in data[0].split()]


def store_eligible(uid: int, header: email.message.Message, full: email.message.Message, matched_ref: str, state: dict[str, Any]) -> Path:
    mid = normalize_msgid(header.get("Message-ID")) or f"<missing-{uid}@local>"
    sender = single_from(header)
    digest = hashlib.sha256(f"{uid}:{mid}".encode()).hexdigest()[:12]
    path = INBOX_ELIGIBLE / f"uid{uid}_{digest}.json"
    if path.exists():
        return path
    payload = {
        "schema_version": 1,
        "eligibility": "reply_to_tracked_outbound",
        "processing_status": "new",
        "uid": uid,
        "received_at_utc": iso_now(),
        "from_address": sender,
        "from_header": header.get("From", ""),
        "subject": header.get("Subject", ""),
        "message_id": mid,
        "in_reply_to": normalize_msgid(header.get("In-Reply-To")),
        "references": extract_msgids(header.get("References")),
        "matched_outbound_message_id": matched_ref,
        "matched_outbound": state.get("outbound", {}).get(matched_ref, {}),
        "body_text": extract_text(full),
        "attachments": attachment_metadata(full),
        "reply_constraints": {
            "reply_to_sender_only": True,
            "must_remain_in_thread": True,
            "do_not_add_new_recipients": True,
            "owner_escalation_rules": "publication_scout/HUMAN_HANDOFF_POLICY.md",
        },
    }
    INBOX_ELIGIBLE.mkdir(parents=True, exist_ok=True)
    save_json(path, payload)
    return path


def poll_inbox(settings: dict[str, Any], config: dict[str, Any], state: dict[str, Any], imap: imaplib.IMAP4_SSL) -> tuple[int, int]:
    inbox = str(config.get("inbox_folder", "INBOX"))
    typ, _ = imap.select(inbox, readonly=True)
    if typ != "OK":
        raise RuntimeError(f"unable to select {inbox}")
    uidnext_before = imap_uidnext(imap, inbox)
    initial = not bool(state.get("initialized"))
    if initial:
        uids = initial_uid_search(imap, int(config.get("initial_inbox_lookback_days", 14)))
    else:
        uids = incremental_uid_search(imap, int(state.get("last_inbox_uid", 0)))

    max_per_run = int(config.get("max_inbox_headers_per_run", 250))
    if len(uids) > max_per_run:
        uids = uids[-max_per_run:] if initial else uids[:max_per_run]

    eligible = 0
    ignored = 0
    highest = int(state.get("last_inbox_uid", 0))
    for uid in uids:
        highest = max(highest, uid)
        header_bytes = fetch_header(imap, uid)
        header = email.message_from_bytes(header_bytes, policy=email.policy.default)
        ok, matched = inbound_is_thread_reply(header, state, settings["email"])
        if not ok or not matched:
            ignored += 1
            continue
        full_bytes = fetch_full(imap, uid)
        full = email.message_from_bytes(full_bytes, policy=email.policy.default)
        path = store_eligible(uid, header, full, matched, state)
        print(f"ELIGIBLE inbound UID {uid}: {path.name}")
        eligible += 1

    if initial and uidnext_before:
        highest = max(highest, uidnext_before - 1)
    state["last_inbox_uid"] = highest
    state["initialized"] = True
    state["metrics"]["eligible_inbound"] = int(state["metrics"].get("eligible_inbound", 0)) + eligible
    state["metrics"]["ignored_inbound"] = int(state["metrics"].get("ignored_inbound", 0)) + ignored
    return eligible, ignored


def connection_test(settings: dict[str, Any], config: dict[str, Any]) -> None:
    imap = connect_imap(settings)
    try:
        box = sent_folder(imap, config)
        typ, _ = imap.select(str(config.get("inbox_folder", "INBOX")), readonly=True)
        if typ != "OK":
            raise RuntimeError("INBOX select failed")
        print(f"IMAP_OK sent_folder={box}")
    finally:
        try:
            imap.logout()
        except Exception:
            pass
    context = ssl.create_default_context()
    if settings["smtp_port"] == 465:
        with smtplib.SMTP_SSL(settings["smtp_host"], settings["smtp_port"], context=context, timeout=45) as smtp:
            smtp.login(settings["email"], settings["password"])
            print("SMTP_AUTH_OK")
    else:
        with smtplib.SMTP(settings["smtp_host"], settings["smtp_port"], timeout=45) as smtp:
            smtp.ehlo()
            smtp.starttls(context=context)
            smtp.ehlo()
            smtp.login(settings["email"], settings["password"])
            print("SMTP_AUTH_OK")


def sync() -> None:
    if not enabled():
        print("Titan emailer disabled: set TITAN_EMAILER_ENABLED=true to activate.")
        return
    config = load_config()
    state = load_state()
    settings = titan_settings(config)
    imap = connect_imap(settings)
    try:
        sbox = sent_folder(imap, config)
        sent, skipped = send_pending(settings, config, state, imap, sbox)
        typ, _ = imap.select(str(config.get("inbox_folder", "INBOX")), readonly=True)
        if typ != "OK":
            raise RuntimeError("INBOX select failed after sending")
        eligible, ignored = poll_inbox(settings, config, state, imap)
        state["last_sync_utc"] = iso_now()
        save_json(STATE_PATH, state)
        print(f"SYNC_OK sent={sent} idempotent_skips={skipped} eligible={eligible} ignored_headers={ignored}")
    finally:
        try:
            imap.logout()
        except Exception:
            pass


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["sync", "test-connection"])
    args = ap.parse_args()
    config = load_config()
    if args.command == "sync":
        sync()
    else:
        if not enabled():
            raise RuntimeError("set TITAN_EMAILER_ENABLED=true for connection test")
        connection_test(titan_settings(config), config)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
