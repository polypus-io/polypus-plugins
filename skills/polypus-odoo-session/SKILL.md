---
name: polypus-odoo-session
description: Write the session JSON for an Odoo working profile. Use at the end of a substantive turn after that profile was loaded or created.
---

`project` is the folder Claude Code has open. Do not use this skill folder as the place to write.

The session is layer A. A turn that loaded or created a profile is not finished until this file exists.

Before the final reply, write `<project>/claude_workspace/<id>/sessions/DD-MM-YYYY/<uuid>.json`.

The day folder uses the operator clock, Chile, UTC−4. Fields:

- `id`
- `profile`
- `created`
- `title`
- `summary`
- `messages`, each with `role`, `content`, and `at`
- `files_referenced`
- `plans`
- `scripts_used`
- `scripts_created` for each task file saved under that profile's `scripts_dir`

Do not put an API key, a token, or a password in the file. Do not write the JSON at the `sessions/` root. Confirm the path you wrote.
