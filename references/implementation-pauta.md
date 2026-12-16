# Profile implementation checklist

Operational checklist for a Claude Odoo profile. Technical model: [`memory-model.md`](memory-model.md).

## New profile

1. Copy `templates/roles/<role>/` into `<project>/claude_workspace/<id>/`. The four files are `profile.md`, `SOUL.md`, `USER.md`, and `MEMORY.md`. Also copy `docs/MEMORY_MODEL.md` and `sessions/README.md`.
2. Do not replace that set with a shorter one.
3. The role is `odoo-operator` unless the user asks for sales, purchases, deliveries, or receipts (`odoo-sales-ops`).
4. Register the id in `<project>/claude_workspace/registry.json`. Mark `session_dir`, `skills`, and `scripts_dir`. Write `<project>/.claude/agents/<id>.md`.
5. Layer A is `sessions/DD-MM-YYYY/<uuid>.json` (Chile, UTC−4). There is no separate program in this plugin.

## Every turn with a profile

1. Read `profile.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, and `docs/MEMORY_MODEL.md` before any Odoo tool and before the reply.
2. Follow the **Always** and **Never** lines and the red lines.
3. Before the final reply, write the session JSON in `session_dir`. A turn without that file is unfinished.

## Close of a turn

| Order | Action |
|---|---|
| 1 | Session JSON in `sessions/DD-MM-YYYY/<uuid>.json`. |
| 2 | Append to `USER.md` or `MEMORY.md` when a decision is stable. |
| 3 | `log/DD-MM-YY/` only when the role needs a written report. |

## Do not

- Put secrets in `sessions/`, `MEMORY.md`, or `log/`.
- Use a `logs/` folder. Sessions are `sessions/DD-MM-YYYY/`.
- Write a new JSON at the `sessions/` root.
- Replace the copied profile files with a shorter set in the turn that created them.
