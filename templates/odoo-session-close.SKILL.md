---
name: odoo-session-close
description: Close a turn for this Odoo profile. Use at the end of substantive work to write the session JSON and keep task scripts in the profile.
---

The open project is the destination. Read `claude_workspace/registry.json`. The active id is marked with `session_dir`, `skills`, and `scripts_dir`.

1. Write that id in `claude_workspace/.active-profile` before other work.
2. Read that profile's `AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, and `docs/MEMORY_MODEL.md`.
3. Save a new task script in `scripts_dir` with a stable file name. Do not leave it in a temporary directory or inside this skill.
4. The session JSON belongs in `session_dir`, under `sessions/DD-MM-YYYY/<uuid>.json`. A Stop hook writes it when the message ends. Before the final reply, also run `scripts/session_write.py` in that profile.

Pass `--title`, `--summary`, one `--message` per turn (`user:` and `assistant:`), `--file` for each path you read or edited, and `--script-created` for each script added under `scripts_dir`.

Do not put an API key, a token, or a password in the arguments.
