# Memory model — new and updated managed profiles

Canonical rule for **all** profiles under `cursor_workspace/agent_profiles/`. Skill: `agent-profile-create`.

## Three layers (do not mix)

| Layer | Store | When | Content |
|-------|--------|------|---------|
| **A. Cursor conversation** | `sessions/DD-MM-YYYY/<id>.json` | End of every substantive turn | `messages` (user + assistant), `files_referenced`, `plans`, `scripts_used`, `scripts_created`. Day folder = Chile UTC−4. **Not** secrets. |
| **B. Durable persona** | `USER.md`, `MEMORY.md` (or `memories/*`) | Main session with operator; when a rule or decision is stable | Directives and distilled facts. OpenClaw-style. |
| **C. Domain structured** | **Optional** SQLite (`data/*.db`) | Only when the role needs queryable domain notes (e.g. instanciador: slug/port decisions) | Tags, decisions, recall. **Not** a substitute for layer A. |

## Decision guide

| Need | Use |
|------|-----|
| Full chat trace for one Cursor session | **JSON only** (A) |
| Searchable operational decisions across weeks | SQLite (C) **plus** summary in session JSON |
| Long-term operator preferences | **USER.md** (B) |
| Long-term non-profile facts | **MEMORY.md** (B) |
| Dated human reports (monitor) | `log/DD-MM-YY/` — not conversation |

**Wrong:** store every assistant turn in SQLite for Cursor profiles without layer A.  
**Wrong:** use only JSON and skip `memory_write` / SQLite when the profile already defines domain closure (Alex).

## Profile variants

### Frontend developer (e.g. `irisviel`)

- **A** mandatory (`sessions/DD-MM-YYYY/<id>.json`).
- **B** `USER.md` + `MEMORY.md` at profile root.
- **C** none.
- **Deliverables:** `log/DD-MM-YY/` only when a UI review needs a written report. Does not add business models.

### Migration mapper (e.g. `chaster`)

- **A** mandatory (`sessions/DD-MM-YYYY/<id>.json`).
- **B** `USER.md` + `MEMORY.md` at profile root.
- **C** `docs/maps/latest.json` (addon inventory 17↔20, not chat).
- **Deliverables:** `log/DD-MM-YY/MAPA_MIGRACION.md`. Does not implement the port.

### Monitor / steward (e.g. `caesar`)

- **A** mandatory (`sessions/DD-MM-YYYY/<id>.json`).
- **B** `USER.md` + `MEMORY.md` at profile root.
- **C** none (use `docs/inventory.json` as registry data, not chat DB).
- **Deliverables:** `log/DD-MM-YY/` for Odoo log reports.

### Instanciador (e.g. `alex`)

- **A** mandatory (`sessions/DD-MM-YYYY/<id>.json`) on Cursor.
- **B** `memories/USER.md`, `memories/MEMORY.md`, daily files.
- **C** `data/notes.db` after an instance task. The notes database is not a substitute for the session JSON.
- When the work is substantive, write the session JSON and update the notes database.

## Bootstrap checklist (new profile)

1. `sessions/README.md` and `plans/`.
2. Document layers A–C in `profile.md` and `docs/MEMORY_MODEL.md`.
3. If SQLite: keep `*.db` gitignored; never put chat transcripts in DB only.
4. Register in `registry.json` + `.cursor/subagents/<id>.md`.

## Updating existing profiles

1. Add missing `sessions/`.
2. Add a **Memory model** section to `profile.md`.
3. Do not remove an existing notes database. Add the session JSON alongside.