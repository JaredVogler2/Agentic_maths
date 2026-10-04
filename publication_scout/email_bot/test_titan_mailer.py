#!/usr/bin/env python3
from email import policy
from email.parser import BytesParser
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import titan_mailer as tm


def msg(raw: str):
    return BytesParser(policy=policy.default).parsebytes(raw.encode())


def main():
    state = {
        "outbound": {
            "<m1@example.com>": {
                "to": ["expert@uni.edu"],
                "cc": []
            }
        }
    }

    legit = msg(
        "From: Expert <expert@uni.edu>\n"
        "In-Reply-To: <m1@example.com>\n"
        "Message-ID: <r1@uni.edu>\n"
        "Subject: Re: proof\n\n"
    )
    assert tm.inbound_is_thread_reply(legit, state, "me@example.com") == (True, "<m1@example.com>")

    spoof = msg(
        "From: spam@evil.test\n"
        "In-Reply-To: <m1@example.com>\n"
        "Message-ID: <x@evil.test>\n"
        "Subject: hello\n\n"
    )
    assert tm.inbound_is_thread_reply(spoof, state, "me@example.com") == (False, None)

    unrelated = msg(
        "From: Expert <expert@uni.edu>\n"
        "Message-ID: <new@uni.edu>\n"
        "Subject: unrelated new thread\n\n"
    )
    assert tm.inbound_is_thread_reply(unrelated, state, "me@example.com") == (False, None)

    autoresponder = msg(
        "From: Expert <expert@uni.edu>\n"
        "In-Reply-To: <m1@example.com>\n"
        "Auto-Submitted: auto-replied\n"
        "Message-ID: <auto@uni.edu>\n"
        "Subject: out of office\n\n"
    )
    assert tm.inbound_is_thread_reply(autoresponder, state, "me@example.com") == (False, None)

    assert tm.deterministic_message_id("abc", "me@example.com") == tm.deterministic_message_id("abc", "me@example.com")

    follow_state = {
        "outbound": {
            "<m1@example.com>": {
                "to": ["expert@uni.edu"],
                "cc": [],
                "opportunity_id": "PS-L049"
            }
        }
    }
    tm.validate_followup_item(
        {"opportunity_id": "PS-L049", "in_reply_to": "<m1@example.com>"},
        follow_state,
        "expert@uni.edu",
    )
    try:
        tm.validate_followup_item(
            {"opportunity_id": "PS-L049", "in_reply_to": "<m1@example.com>"},
            follow_state,
            "other@uni.edu",
        )
    except RuntimeError:
        pass
    else:
        raise AssertionError("follow-up to an untracked recipient should be rejected")

    print("PASS")


if __name__ == "__main__":
    main()
