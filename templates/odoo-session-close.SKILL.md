---
name: odoo-session-close
description: Close a turn for this Odoo profile. Use at the end of substantive work to write the session JSON and keep task scripts in the profile.
---

The open project is the destination. Read `claude_workspace/registry.json`. The active id is marked with `session_dir`, `skills`, and `scripts_dir`.

1. Write that id in `claude_workspace/.active-profile` before other work.
2. Read that profile's `profile.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, and `docs/MEMORY_MODEL.md`.
3. Save a new task note in `scripts_dir` as Markdown, with a stable file name. Do not leave it in a temporary directory.
4. Before the final reply, write the session JSON in `session_dir`, under `sessions/DD-MM-YYYY/<uuid>.json`.

Do not put an API key, a token, or a password in the file.
