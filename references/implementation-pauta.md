# Profile implementation checklist

Operational checklist for a Claude Odoo profile. Technical model: [`memory-model.md`](memory-model.md).

## New profile

1. Run `odoo_profile_bootstrap.py`. It creates `sessions/`, `plans/`, `log/`, `scripts/session_write.py`, `docs/MEMORY_MODEL.md`, and `AGENTS.md` with the memory section. Layer A JSON lives in `sessions/DD-MM-YYYY/` (Chile, UTC−4).
2. The four files come from the `templates/roles/<role>/` folder next to the bootstrap. Do not replace them with a shorter set.
3. `--role` selects the variant. Default is `odoo-operator`. `odoo-sales-ops` covers sales, purchases, and receipts. `odoo-code-reviewer` reads the repositories named in that role before an opinion.
4. Register the id in `<project>/claude_workspace/registry.json` and write `<project>/.claude/agents/<id>.md`. The script does both.
5. Variant in `docs/MEMORY_MODEL.md` is `odoo-operator`: layers A and B, no SQLite. Deliverables, when a report is needed, go in `log/DD-MM-YY/`.

## Existing profile

1. Add `sessions/README.md` and `scripts/session_write.py` when they are missing. Run the bootstrap with `--force` for that id rather than writing the files by hand.
2. `AGENTS.md` keeps the memory table (layers A–C plus deliverables).
3. `USER.md` keeps the dated directives. Layer A stays mandatory.

## Every turn with a profile

1. Read `AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, and `docs/MEMORY_MODEL.md` before any Odoo tool and before the reply.
2. Follow the **Always** and **Never** lines and the red lines. Do not replace those files with a shorter set.
3. Before the final reply, run `<project>/claude_workspace/<id>/scripts/session_write.py`. The JSON lands in `sessions/DD-MM-YYYY/<id>.json`. A turn without that file is unfinished.

## Close of a turn

| Order | Action |
|---|---|
| 1 | The profile's `scripts/session_write.py` (layer A) before the final reply. Destination: `sessions/DD-MM-YYYY/<id>.json`. |
| 2 | `USER.md` / `MEMORY.md` when a decision is stable (B). Append. Do not rewrite the file from scratch. |
| 3 | `log/DD-MM-YY/` only when the role needs a written report. |

## Do not

- Store the conversation only in SQLite.
- Put secrets in `sessions/`, `MEMORY.md`, or `log/`.
- Use a `logs/` folder. Sessions are `sessions/DD-MM-YYYY/`.
- Write a new JSON at the `sessions/` root.
- Write `AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, or `registry.json` by hand when the script can create them.
