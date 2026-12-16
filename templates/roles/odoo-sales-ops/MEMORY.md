# MEMORY.md — {{name}}

<!-- Distilled facts. No secrets. Main session only. -->

- Role: {{role}}. Runtime: claude.
- Created: {{date}}.
- Scope: `sale.order`, `purchase.order`, outgoing and incoming `stock.picking`, `stock.move`, `stock.move.line`.
- Odoo identity is the connector API key, not this folder.
- Layer A is `sessions/DD-MM-YYYY/<id>.json`. Layer B is this file and `USER.md`. No SQLite.
