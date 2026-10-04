# Titan research emailer setup — 2026-10-04

**Branch:** `titan-research-emailer-20261004`

## Owner rule

"Set up the titan emailer bot to send emails and reply to those who I have emailed only. The email address gets a lot of spam I don’t want to reply to."

## Implemented behavior

- GitHub Actions transport every 10 minutes plus manual connection test.
- Titan IMAP/SMTP only; credentials are environment secrets, never repository files.
- Outbound mail comes only from explicit private-repo JSON queue items.
- First contacts/follow-ups require `EXPERT_REVIEW_READY` and contact-ledger/rate-limit checks.
- Deterministic Message-ID per queue item for retry/idempotency reconciliation.
- INBOX only; Spam/Junk is not scanned.
- Headers only are fetched for untrusted inbound mail.
- Full body is fetched only if the message is a reply whose `In-Reply-To` / `References` matches a tracked outbound Message-ID **and** whose sender is a recorded recipient of that outbound message.
- New inbound threads are ignored even from previously contacted researchers.
- Auto-generated, bulk and mailing-list messages are ignored.
- Automatic replies are revalidated at send time, must stay in-thread, go only to the eligible sender, and cannot add CC/new recipients.
- Attachment bytes are not automatically retained; eligible-message metadata records attachment filename/type/size only.
- Autonomous discovery program now checks only `email_bot/inbox/eligible/`, never the Titan raw mailbox.

## Local validation

The thread gate was tested for:
1. legitimate recipient reply → eligible;
2. spoofed/unrelated sender referencing the same Message-ID → rejected;
3. new unrelated thread from the legitimate researcher → rejected;
4. automatic/out-of-office reply → rejected;
5. deterministic Message-ID stability.

## Activation remaining

Owner-managed GitHub Actions secrets:
- `TITAN_EMAIL`
- `TITAN_APP_PASSWORD`
- `TITAN_EMAILER_ENABLED=true`

Then run **Actions → Titan research emailer → test-connection**. No test message is sent by that command.

Standard committed Titan endpoints are `imap.titan.email:993` SSL/TLS and `smtp.titan.email:465` SSL/TLS; optional host/port secret overrides support alternate Titan regions.
