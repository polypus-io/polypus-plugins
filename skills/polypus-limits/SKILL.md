---
name: polypus-limits
description: Explain what this Polypus user can and cannot do. Use when the user asks for permissions, limits, why a tool is missing, or whether a write is allowed.
---

Answer from this turn's connector, not from a fixed customer list. Read `references/limits.md` for the rules that do not depend on the user.

1. Call `odoo_list_instances` and `odoo_list_companies` for the instance in question. The `operations` array is what this user can do on that company.
2. Call `agents_list` when the question is about agents. A missing tool means the token or the grant does not allow it.
3. Say what is allowed in one short list, then what is refused.
4. Writes of administration models are refused by the server even when `write` is in `operations`. Name the model if the user asked about one, and point at the blocked-model list in `references/limits.md`.
5. Do not offer a browser login or a mailbox read. This version does not include those tools.
