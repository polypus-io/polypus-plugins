---
name: polypus-odoo-session
description: Write the session JSON for an Odoo working profile. Use at the end of a substantive turn after that profile was loaded or created, and whenever the profile's AGENTS.md or USER.md says to save the session.
---

`project` is the folder Claude Code has open. Do not `cd` into this skill folder.

The session is layer A. A turn that loaded or created a profile is not finished until this file exists.

1. Read `<project>/claude_workspace/workspace.json` and take the `python` value. If the key is missing, ask for the absolute interpreter path for this project, write only that key, and stop. Do not guess a path. Do not call `python` from `PATH`.
2. The script is `<project>/claude_workspace/<id>/scripts/session_write.py`. That is the copy the bootstrap left in the profile. Do not look for `cursor_workspace/scripts/session_write.py`. Do not walk parent folders. If the profile copy is missing, stop and say the profile is incomplete.
3. Before the final reply, run the interpreter from step 1:

```text
<python> <project>/claude_workspace/<id>/scripts/session_write.py --project <project> --python <python> --profile <id> --title "<short>" --summary "<one line>" --message user:"<user text>" --message assistant:"<reply summary>"
```

Add `--file` for each path you read or edited. Add `--script-used` for the bootstrap when this turn ran it.

4. Do not put an API key, a token, or a password in the arguments. Confirm the printed path is `<project>/claude_workspace/<id>/sessions/DD-MM-YYYY/<uuid>.json`. If the process does not exit 0, show the error. Do not invent the path.
