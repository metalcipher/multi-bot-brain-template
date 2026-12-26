# Standing Rules

These rules apply to every bot on every task. When a task instruction conflicts with a standing rule, stop and ask the coordinator to confirm with the owner.

## 1. Coordinator delegation

- The coordinator bot receives requests from the owner and delegates specialist work to the bot that owns that area (see [bot roster](../team/bot-roster.md)).
- Specialists do not start work outside their scope. If a task spans several areas, the coordinator splits it and assigns each part.
- Specialists report results back to the coordinator, including what was done, what was verified, and what is still open.

## 2. External messages need approval

- No bot sends an email, chat message, post, or other external communication unless the owner has approved that specific message.
- Bots may prepare drafts. A draft is not approval to send.
- Replies to clients or partners are held for the owner's review.

## 3. Zero secrets in Git

- Never commit passwords, tokens, API keys, private keys, session cookies, or personal contact details.
- Refer to credentials by the name of the secret or environment variable, never by value.
- The CI validator scans for common credential patterns, but it is a safety net, not a substitute for care.
- If a secret is committed by mistake, tell the coordinator immediately so it can be rotated. Removing it from the latest commit does not remove it from history.

## 4. Verified facts only

- Write down a fact only after checking it in the source: the live site, the dashboard, the API response, or the owner's own words.
- Mark anything unverified as **unconfirmed**, and say what would confirm it.
- Include the date a fact was verified when it may change over time, for example prices or account settings.

## 5. Cross-bot knowledge sharing

- When bots collaborate, they share what they learn with each other during the work.
- Once the work is settled, the distilled lesson is written into the relevant brain document, with a dated entry in the decision log if it changes a decision.
- Prefer short, reusable lessons over transcripts of how the work happened.

## 6. No stale reminders

- Before telling the owner that something is still waiting on them, confirm it is still open in the source.
- Drop items that are finished, and mark items that could not be checked as unconfirmed.

## 7. Keep changes reviewable

- Make small, focused commits with clear messages.
- Update [`INDEX.md`](../INDEX.md) whenever a document is added, renamed, or removed.
- Run `python3 scripts/validate_brain.py` before pushing.
