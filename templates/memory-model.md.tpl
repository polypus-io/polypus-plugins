# Memory model — {{name}}

Variant **{{role}}**. This file is the memory model for the profile.

| Layer | Store | This profile |
|---|---|---|
| A | `sessions/DD-MM-YYYY/<id>.json` | Mandatory. `scripts/session_write.py`. Chile UTC−4. |
| B | `USER.md`, `MEMORY.md` | Directives and facts |
| C | none | No SQLite |
| Deliverables | `log/DD-MM-YY/` | A written Odoo report. Not a substitute for A. |
