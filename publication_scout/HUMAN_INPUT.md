# HUMAN_INPUT — owner decisions and feedback

The owner (Jared Vogler, `JaredVogler2`) writes decisions here. Agents read this file every run, acknowledge each new
entry with a dated line below it, and never rewrite the owner's text (`prompts/DAILY_DISCOVERY_PROGRAM.md` §15.1).

## Kinds of standing entry (descriptions only, not entries; agents never fill them in)

None of these exists until the owner adds it under "Entries", with a date. Kinds:
* **Employment-IP scope** (brief §3.5): fields cleared, fields excluded, or a written release.
* **Invention seed** (brief §2.4): a specific technical problem and your proposed solution, however rough, in your own
  words.
* **Data access** (brief §3.2): data you hold in your own name, with its terms.
* **Collaborator** (brief §3.2, §3.4): a domain expert you have arranged, and what they may see.

## Entries

(none yet)

## Relayed owner instructions (verbatim, from a live chat session; not owner-written entries)

The owner gave these instructions in session `session_01QqUN5gzN9GHQqX4A4FHaJ3` on 2026-10-02 (UTC). They are copied
word for word. The owner may confirm, edit or delete them; nothing here goes beyond the quoted words.

* "Update my discovery etc prompts accordingly the intent is to maximize novel publications discoveries breakthroughs
  patents inventions etc" (acted on: `prompts/DAILY_DISCOVERY_PROGRAM.md` v1.2, Agentic_maths PR #134).
* "Run a scout and determine what other subject areas outside of what we stated is prime for breakthroughs. Add those
  to the candidates for researching and acting on" (acted on: breakthrough-area scout, added to the lead pool in a
  follow-up PR).

The owner gave this instruction in session `session_01CBC8nYguV5yT7rEX7X1Sdv` on 2026-10-04 (UTC), copied word for
word (nothing here goes beyond the quoted words):

* "Proceed solving or advancing highest probability closest to move discovery verification items now" (acted on by
  run `claude/jolly-faraday-8pbn9a`, 2026-10-04 01:57 UTC: for that session, work was chosen by probability and
  closeness of the next ladder move instead of the v1.3 randomized draw; see DAILY_REPORTS/2026-10-04.md).

The owner gave these instructions in the live ChatGPT session on 2026-10-04 (EDT), copied word for word:

* "I want to set this discovery+publication workflow to auto send emails and replies when needed to continue with research (finding collaborators, expert human review, finding people to take ownership and just list me as a co-author. I do not want to be a primary author I just want to keep discovering breakthroughs."
* "Proceed with this set up now"

Implementation note: the program interprets "list me as a co-author" only subject to actual scholarly contribution and venue authorship standards; it must not seek honorary authorship. Automated expert outreach is authorized only under `publication_scout/HUMAN_HANDOFF_POLICY.md`.

The owner gave this instruction in the live ChatGPT session on 2026-10-04 (EDT), copied word for word:

* "Set up the titan emailer bot to send emails and reply to those who I have emailed only. The email address gets a lot of spam I don’t want to reply to."

Implementation interpretation: Titan transport may send approved research outreach, but automatic inbound handling is
strictly limited to replies whose thread ancestry contains a Message-ID previously sent by the research bot and whose
sender is exactly a recorded recipient of that outbound message. New inbound threads are ignored even from known
contacts; Spam/Junk is never scanned.

## Agent acknowledgements

* 2026-10-02 (scheduled run, session_01QqUN5gzN9GHQqX4A4FHaJ3): file created; no owner entries to acknowledge.
* 2026-10-03 (scheduled run claude/jolly-faraday-jywcwv): no new owner entries; relayed instructions unchanged.
* 2026-10-03 (scheduled run claude/jolly-faraday-49ssgh): no new owner entries; relayed instructions unchanged.
* 2026-10-03 (scheduled run claude/jolly-faraday-4236np): no new owner entries; relayed instructions unchanged.
* 2026-10-03 (scheduled run claude/jolly-faraday-tnc5k0): no new owner entries; relayed instructions unchanged.
* 2026-10-04 (scheduled run claude/jolly-faraday-0vi36n): no new owner entries; relayed instructions unchanged; no owner comments on issue #139 beyond agent-posted summaries.
* 2026-10-04 (run claude/jolly-faraday-8pbn9a): no new owner-written entries; relayed the owner's 2026-10-04 live instruction above.
* 2026-10-04 (scheduled run claude/jolly-faraday-7vsbpx): no new owner-written entries; acknowledged the relayed 2026-10-04 live instruction; scheduled run kept the v1.3 draw and asked the owner whether the instruction should apply to scheduled runs (report, Action needed).
* 2026-10-04 (scheduled run claude/jolly-faraday-ydip6g): no new owner entries; relayed instructions unchanged.

* 2026-10-04 (publication handoff setup): recorded the owner's autonomous expert-outreach instruction; created the handoff policy and staged PS-L049's claim-specific review package. Mail transport and standalone repository creation remain external setup steps.

* 2026-10-04 (Titan emailer setup): recorded the owner's spam-avoidance/thread-only reply instruction; implemented the strict header-first thread gate in `publication_scout/email_bot/` and the scheduled GitHub Actions transport. Activation awaits owner-managed Titan credentials in GitHub Actions secrets.


The owner gave this instruction in the live ChatGPT session on 2026-10-04 (EDT), copied word for word:

* "I want to add advanced physics, quantum, nuclear physics, nuclear chemistry, quantum chemistry, quantum physics, quantum computing, advanced engineering and abstract sciences to the list of explored sciences for novel breakthroughs and publication, patent, invention opportunities. Update github wherever necessary to advance the scheduled routine prompts and md files accordingly."

Implementation interpretation: `prompts/DAILY_DISCOVERY_PROGRAM.md` v1.5 makes these explicit protected discovery domains, adds a seven-day scouting bootstrap for the newly explicit areas, preserves randomized/starvation-protected research selection after intake, and keeps nuclear-domain work within safe peaceful theoretical/computational/observational/safety-oriented boundaries. Patent/invention scouting remains subject to the program's inventorship, employment-IP, filing and public-disclosure rules.
