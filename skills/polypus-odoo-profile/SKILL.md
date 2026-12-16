---
name: polypus-odoo-profile
description: Create or list an Odoo working profile on disk. Use when the user asks for a profile, a persona, or an agent that should remember how it works with Odoo.
---

A profile is how Claude behaves. The Odoo user stays the owner of the connector API key.

Follow `references/implementation-pauta.md` and `references/memory-model.md`. A profile is `profile.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, `docs/MEMORY_MODEL.md`, `sessions/`, and `.claude/agents/<id>.md`. Copy them from `templates/`. Do not replace that layout with a shorter set.

`project` is the folder Claude Code has open. Do not use this skill folder as the place to write.

1. List: read `<project>/claude_workspace/registry.json` and reply with each id and `canonical_path`. A missing registry is not an error. Create it as JSON with `version` 1, `runtime` `claude`, and `profiles` as an object.
2. Create only when the user asks for a new profile. `--name` is kebab-case. `--role` is `odoo-operator` unless the user asks for sales, purchases, deliveries, or receipts (`odoo-sales-ops`).
3. Copy `templates/roles/<role>/profile.md`, `SOUL.md`, `USER.md`, and `MEMORY.md` into `<project>/claude_workspace/<id>/`. Replace `{{name}}`, `{{role}}`, `{{description}}`, and `{{date}}`. If that role folder is missing, copy `templates/profile.md` and the three files beside it. Also copy `templates/memory-model.md` to `docs/MEMORY_MODEL.md`, and `templates/sessions.README.md` to `sessions/README.md`.
4. Register the id. `session_dir` is `claude_workspace/<id>/sessions`. `scripts_dir` is `claude_workspace/<id>/scripts`. `skills` lists `odoo-session-close`.
5. Write `<project>/.claude/agents/<id>.md` with the profile name, the description, and the instruction to read `profile.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, and `docs/MEMORY_MODEL.md`.
6. A folder that has no `profile.md` is not a profile. Copy the templates again for that id.
7. Read the four files and `docs/MEMORY_MODEL.md` before the reply. Follow the startup list, the role table, the red lines, and every **Always** and **Never** line.
8. Follow `polypus-odoo-session` before the final reply.
9. Reply with the profile path and the session path. Do not invent an instance host. Do not paste an API key, a token, or a password.

Do not add, remove, or rewrite a file you copied from the templates in that same turn. Reading those files and writing the session JSON are required. If the user wants a later change, edit the copied file.
