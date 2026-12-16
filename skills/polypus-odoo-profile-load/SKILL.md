---
name: polypus-odoo-profile-load
description: Load an Odoo working profile before Polypus tools. Use when the user names a profile id that exists in the open project's claude_workspace/registry.json, and at the start of a turn after that profile was created.
---

`project` is the folder Claude Code has open. Do not read a `claude_workspace` folder that sits inside this skill.

1. Read `<project>/claude_workspace/registry.json`. If the named id is not there, say so and stop. Do not invent a profile.
2. Read these files in `<project>/claude_workspace/<id>/` before any `odoo_` or `agents_` tool, and before the reply:
   - `profile.md`
   - `SOUL.md`
   - `USER.md`
   - `MEMORY.md`
   - `docs/MEMORY_MODEL.md`
3. Follow the startup list, the role table, the red lines, and every **Always** and **Never** line. Also follow `references/implementation-pauta.md` and `references/memory-model.md` next to this skill. Work as that persona for the rest of the turn. Then follow `polypus-start` for the connector.
4. Before the final reply, follow `polypus-odoo-session`. A loaded profile without a new session JSON is an unfinished turn.
5. Do not paste an API key, a token, or a password from those files. If one is present, skip it and tell the user it does not belong in the profile. Do not rewrite `profile.md`, `SOUL.md`, `USER.md`, or `MEMORY.md` in the turn that only loaded them.
