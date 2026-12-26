# API Notes Template

Copy this file for each API or platform the team integrates with. Record only behavior that has been verified, and note the date and how it was checked.

## Service

- **Name:** <service name>
- **Documentation:** <public documentation URL>
- **Authentication method:** <for example, OAuth or API key stored as an environment variable>
- **Credential reference:** <name of the secret, never its value>
- **Last verified:** <YYYY-MM-DD>

## Verified quirks

| Date | Behavior | How it was verified | Impact |
| --- | --- | --- | --- |
| <YYYY-MM-DD> | <what the API actually does> | <request, dashboard, or doc page> | <what bots should do differently> |

## Rate limits

| Limit | Value | Source | Notes |
| --- | --- | --- | --- |
| Requests per minute | <value or "unconfirmed"> | <doc or response header> | <retry or backoff guidance> |
| Daily quota | <value or "unconfirmed"> | <doc or dashboard> | |

## Pricing gotchas

- <For example: a feature is only available on a paid tier.>
- <For example: usage is billed per request, per token, or per seat.>
- <For example: cached or repeated input may be billed differently.>

## Integration checklist

- [ ] Credentials are stored in a secrets manager or environment variable, not in Git.
- [ ] The integration uses the least privilege it needs.
- [ ] Errors and rate-limit responses are handled with retries and backoff.
- [ ] Write operations that affect customers or cost money require owner approval.
- [ ] Tested against a non-production environment where one exists.
- [ ] Quirks and limits above are dated and verified.
- [ ] [`INDEX.md`](../INDEX.md) links to this file.
