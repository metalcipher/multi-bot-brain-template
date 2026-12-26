# Active Projects

Example tracker. Keep one row per project, and record every decision in the append-only log below.

## Tracker

| ID | Project | Owner bot | Status | Next step |
| --- | --- | --- | --- | --- |
| NS-01 | Northstar Goods homepage refresh | Web Engineer | In progress | Prepare draft layout for owner review. |
| NS-02 | Northstar Goods search audit | SEO Specialist | Waiting on review | Owner to approve recommended title changes. |
| NS-03 | Northstar Goods monthly newsletter | Social Ops | Draft ready | Held until owner approves sending. |

Status values: `Planned`, `In progress`, `Waiting on review`, `Blocked`, `Done`.

## Decision Log

Append-only. Add new entries at the bottom. Never edit or delete an earlier entry; if a decision changes, add a new dated line that explains the change.

Format: `- YYYY-MM-DD: <decision and reason>`

- 2026-01-10: Created this tracker so every bot can see project status in one place.
- 2026-01-12: NS-01 draft layouts are reviewed by the owner before any live change, because the homepage is the main sales page.
- 2026-01-15: NS-03 newsletter stays in draft until the owner approves the final text, in line with the external-message approval rule.
- 2026-01-18: NS-02 title changes are handed from the SEO Specialist to the Web Engineer after approval, so only one bot edits the live site.
