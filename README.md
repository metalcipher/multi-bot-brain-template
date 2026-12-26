# Multi-Bot Brain Template

A lightweight, Git-backed shared knowledge base for a team of AI bots: one coordinator plus a set of specialists. Every bot reads the same small set of Markdown files before it starts work, writes decisions back in a dated log, and a CI check keeps links working and secrets out of the repository.

This template is deliberately plain. There is no database, no server, and no dependency beyond Python 3 for the validator. The value is in the conventions: a single entry point, short standing rules, clear ownership per bot, and a written record of why decisions were made.

## Architecture

````mermaid
flowchart TD
    U[Owner] -->|requests and approvals| C[Coordinator Bot]
    C -->|delegates scoped tasks| S1[Specialist Bot: Web]
    C -->|delegates scoped tasks| S2[Specialist Bot: SEO]
    C -->|delegates scoped tasks| S3[Specialist Bot: Social Ops]
    C -->|delegates scoped tasks| S4[Specialist Bot: Finance / Ops]
    S1 -->|reads first, writes lessons back| B
    S2 -->|reads first, writes lessons back| B
    S3 -->|reads first, writes lessons back| B
    S4 -->|reads first, writes lessons back| B
    C -->|routes and maintains| B
    subgraph B[Shared Brain Repo]
        I[INDEX.md]
        R[rules/]
        T[team/]
        BZ[businesses/]
        P[projects/]
        X[technical/]
        V[CI validator]
    end
    I --> R
    I --> T
    I --> BZ
    I --> P
    I --> X
    V -.->|checks links, required files, secret patterns| I
````

The coordinator receives requests from the owner, decides which specialist owns the work, and hands over a scoped brief. Specialists start by reading [`INDEX.md`](INDEX.md), follow the links relevant to their task, and report results back to the coordinator. Anything a specialist learns that other bots will need is distilled into the brain so the next bot does not have to rediscover it.

## What is in the repo

| Path | Purpose |
| --- | --- |
| [`INDEX.md`](INDEX.md) | Table of contents and read-first rules. The only file a bot must open to find everything else. |
| [`rules/standing-rules.md`](rules/standing-rules.md) | Rules that apply to every bot on every task. |
| [`team/bot-roster.md`](team/bot-roster.md) | Who does what, when to escalate, and how to hand work off. |
| [`businesses/example-business.md`](businesses/example-business.md) | How to record one business: brand voice, channels, pricing rules, constraints. |
| [`projects/active-projects.md`](projects/active-projects.md) | Active project tracker with an append-only decision log. |
| [`technical/api-notes-template.md`](technical/api-notes-template.md) | Verified notes on APIs: quirks, limits, pricing gotchas, integration checklist. |
| [`scripts/validate_brain.py`](scripts/validate_brain.py) | Dependency-free validator for links, required files, and secret patterns. |
| [`tests/test_validate_brain.py`](tests/test_validate_brain.py) | Unit tests for the validator. |
| [`.github/workflows/validate.yml`](.github/workflows/validate.yml) | Runs the tests and the validator on every push and pull request. |

## Quick start

1. Click **Use this template** on GitHub to create your own copy, or clone this repository:

   ````bash
   git clone https://github.com/metalcipher/multi-bot-brain-template.git my-brain
   cd my-brain
   ````

2. Keep the repository **private** once it holds real business information. This public copy contains only fictional examples.

3. Customize [`INDEX.md`](INDEX.md): replace the example business and projects with your own, and add a link for every new document.

4. Edit the roster in [`team/bot-roster.md`](team/bot-roster.md) and the rules in [`rules/standing-rules.md`](rules/standing-rules.md) to match your team.

5. Run the validator and the tests:

   ````bash
   python3 scripts/validate_brain.py
   python3 -m unittest discover -s tests -v
   ````

6. Commit. The GitHub Actions workflow runs the same checks on every push and pull request.

## The core pattern

### INDEX.md routing

Bots have limited context and should not read the whole repository on every task. `INDEX.md` is the routing table: a short list of read-first rules, then relative links grouped by area. A bot opens `INDEX.md`, follows only the links that match its task, and stops. Because every document is reachable from the index, the validator can also catch broken links before they mislead a bot.

### Dated decision logs

Project files keep an append-only **Decision Log**. Each entry is one line:

````text
- YYYY-MM-DD: <decision and reason>
````

Entries are never rewritten or deleted. If a decision changes, add a new dated line that says what changed and why. This gives every bot the current state and the history behind it, which prevents old instructions from being re-applied after they were superseded.

### Standing rules

[`rules/standing-rules.md`](rules/standing-rules.md) holds the rules that never depend on a single task: who delegates, what needs the owner's approval, what must never be committed, and how facts are verified. Keeping these in one short file makes them easy to re-read and easy to audit.

### CI link and secret checks

[`scripts/validate_brain.py`](scripts/validate_brain.py) fails the build when:

- `INDEX.md` is missing.
- A required file or directory is missing.
- A relative Markdown link in any `.md` file points to a path that does not exist.
- A text file contains something that looks like a credential, such as a GitHub token, an API secret key, a cloud access key ID, a private key block, or a chat-platform token.

The validator uses only the Python standard library, so it runs anywhere Python 3 is installed:

````bash
python3 scripts/validate_brain.py --root path/to/brain
````

It prints a summary and exits `0` on success or `1` on failure.

## Conventions for contributors

- Use relative Markdown links so the validator can check them.
- Record only verified facts, and note where each fact was confirmed.
- Never commit passwords, tokens, API keys, private keys, or personal contact details. Store credentials in a secrets manager or environment variables, and refer to them by name only.
- Keep documents short. Prefer a new linked file over a long section buried in an existing one.

## License

[MIT](LICENSE)
