---
name: polypus-odoo-profile
description: Create or list an Odoo working profile on disk. Use when the user asks for a profile, a persona, or an agent that should remember how it works with Odoo.
---

A profile is how Claude behaves. The Odoo user stays the owner of the connector API key.

Follow `references/implementation-pauta.md` and `references/memory-model.md`. A profile is the four files, `docs/MEMORY_MODEL.md`, `sessions/`, `scripts/session_write.py`, and `.claude/agents/<id>.md`. Do not replace that layout with a shorter one.

`project` is the folder Claude Code has open. Do not `cd` into this skill folder. Do not use the skill file's directory as the place to write.

1. List: read `<project>/claude_workspace/registry.json` and reply with each id and `canonical_path`. A missing registry is not an error. The bootstrap creates it.
2. Read `<project>/claude_workspace/workspace.json` and take the `python` value. If the key is missing, ask for the absolute interpreter path for this project, write only that key, and stop. Do not create the profile in that turn. Do not guess a path. Do not call `python` from `PATH`.
3. The script is `../../scripts/odoo_profile_bootstrap.py` next to this skill file. Run that file. Do not look for another copy in the open project. Do not walk parent folders. If that file is missing, stop and say the plugin is incomplete. Do not invent a shorter script. Do not write `SOUL.md`, `USER.md`, or `MEMORY.md`.
4. Create only when the user asks for a new profile. Run the interpreter from step 2:

```text
<python> <script> --project <project> --python <python> --name <kebab-id> --role <role> --description "<one line>"
```

`--role` is `odoo-operator` unless the user asks for sales, purchases, deliveries, or receipts (`odoo-sales-ops`).

5. `--name` is kebab-case. The profile is `<project>/claude_workspace/<id>/` and the subagent is `<project>/.claude/agents/<id>.md`. There is no `profiles/` subdirectory. Never write them inside the skill folder.
6. A folder that has no `AGENTS.md` is not a profile. Run the same command again with that `--name`. The script replaces it. If the process does not exit 0, stop and show the error. Do not write `AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, or `registry.json` by hand.
7. When the script exits 0, read these files before the reply. Reading is required. It is not a rewrite:
   - `<project>/claude_workspace/<id>/AGENTS.md`
   - `<project>/claude_workspace/<id>/SOUL.md`
   - `<project>/claude_workspace/<id>/USER.md`
   - `<project>/claude_workspace/<id>/MEMORY.md`
   - `<project>/claude_workspace/<id>/docs/MEMORY_MODEL.md`
   - `references/implementation-pauta.md` and `references/memory-model.md` next to this skill
   Follow the startup list, the role table, the red lines, and every **Always** and **Never** line for the rest of the turn.
8. Follow `polypus-odoo-session` before the final reply. The session JSON is part of the profile.
9. Reply with the printed profile path and the printed session path. Do not invent an instance host. Do not paste an API key, a token, or a password. Do not register that id in a Cursor profile registry.

If the script exits 0, the profile files are complete. Do not add, remove, or rewrite any file the script created. Do not write `AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, `registry.json`, or any folder by hand. Reading those files and writing the session JSON are required. If the user wants a change to a persona file, edit the file the script left — do not start over.
