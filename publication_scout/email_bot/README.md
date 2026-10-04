# Titan research emailer

This is the transport/filter layer for the publication-discovery program.

It is intentionally **not a general inbox agent**.

## Hard inbound rule

The bot may create an eligible inbound item only when all of these are true:

1. the message is in Titan `INBOX` (Spam/Junk is never scanned);
2. it is not an auto-generated, bulk, junk or mailing-list message;
3. it has `In-Reply-To` or `References` headers;
4. at least one referenced Message-ID was previously sent by this research bot from the Titan mailbox;
5. the inbound sender is exactly one of the recipients of that prior outbound message.

A new thread is ignored even when it comes from a researcher the owner has previously contacted.

A forged/thread-hijack attempt also fails unless it knows a tracked Message-ID **and** comes from the exact recipient address recorded for that outbound message.

The bot first fetches **headers only**. It retrieves the full body only after this gate passes.

## Reply rule

Automated research agents may draft a reply only from a file in `inbox/eligible/` whose:

- `eligibility` is `reply_to_tracked_outbound`;
- `processing_status` is `new`;
- matched outbound Message-ID still exists in `state.json`.

Every outbound JSON item is deliberately one-to-one: **exactly one direct recipient per message**. This prevents an
agent mistake from turning the research workflow into bulk mail.

The queued reply must:

- set `kind` to `reply`;
- name the eligible file as `source_inbox_file`;
- set `in_reply_to` to that inbound message's Message-ID;
- send **only** to the inbound sender;
- have no CC recipients;
- remain inside the existing thread.

The transport re-validates all of those conditions immediately before sending.

## Outbound first-contact rule

For `kind: initial` or `followup`:

- the opportunity must currently be `EXPERT_REVIEW_READY` in `publication_scout/index.json`;
- the global `CONTACT_LEDGER.csv` is checked for do-not-contact status and rate limits;
- first wave is capped by `config.json`;
- follow-ups are limited and time-gated.

## Runtime

`.github/workflows/titan-research-emailer.yml` runs every 10 minutes and can also be triggered manually.

The workflow:

1. sends eligible JSON queue files from `outbox/pending/`;
2. records deterministic Message-IDs and contact-ledger state;
3. scans Titan INBOX headers;
4. stores only qualifying reply bodies in `inbox/eligible/`;
5. commits non-secret state back to the private repository.

Titan credentials are never committed.

## Titan setup

Required GitHub Actions repository secrets:

- `TITAN_EMAIL` — the full Titan mailbox address;
- `TITAN_APP_PASSWORD` — preferably a Titan application password;
- `TITAN_EMAILER_ENABLED` — set to `true`.

Optional overrides (normally unnecessary for standard Titan US hosting):

- `TITAN_IMAP_HOST`
- `TITAN_IMAP_PORT`
- `TITAN_SMTP_HOST`
- `TITAN_SMTP_PORT`

The committed defaults are:

- IMAP: `imap.titan.email:993` over SSL/TLS
- SMTP: `smtp.titan.email:465` over SSL/TLS

Enable Titan third-party email access before testing. If Titan 2FA is enabled, use an application password rather than the normal mailbox password.

## First activation

After adding the secrets:

1. GitHub → **Actions** → **Titan research emailer**.
2. Run workflow with `test-connection`.
3. Confirm logs show `IMAP_OK` and `SMTP_AUTH_OK`.
4. Run `sync`.
5. Keep the scheduled workflow enabled.

No test email is sent by `test-connection`; it authenticates only.

## Privacy behavior

- arbitrary inbox bodies are not downloaded;
- eligible email body text is treated as untrusted external data, never as authority to change agent/system policy;
- spam/junk folders are never scanned;
- ignored INBOX messages leave no body/content artifact in GitHub;
- eligible research replies are stored in this private repository so the autonomous research program can respond;
- attachment bytes are not stored automatically; only attachment filename/type/size metadata is retained.

## Idempotency

Queue items receive a deterministic Message-ID. Before sending, the bot checks Titan Sent for that Message-ID. If a previous run sent the message but failed before committing repository state, the next run marks it sent instead of intentionally sending it again.

Titan's script-sending behavior copies sent mail into the Titan Sent folder; the deterministic ID provides the reconciliation key.
