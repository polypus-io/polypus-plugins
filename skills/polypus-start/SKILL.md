---
name: polypus-start
description: Start a Polypus turn. Use when the user mentions Polypus, an Odoo instance, a company in Odoo, an agent, or asks what this connector can do. Load the matching server skill before calling odoo_ or agents_ tools.
---

Use this skill at the start of a turn that needs Polypus.

1. If the Polypus connector is not connected, say so and stop. Do not invent a host.
2. Call `polypus_list_skills`. Keep each `id`, `name`, and `keywords`.
3. `project` is the folder Claude Code has open. If the user names a profile listed in `<project>/claude_workspace/registry.json`, or this turn just created one, follow `polypus-odoo-profile-load` after this list and before any `odoo_` or `agents_` tool. Before the final reply, follow `polypus-odoo-session`. If that profile lists GitHub repositories, follow `polypus-github-setup` before an opinion about that code.
4. If the user message contains a keyword from that list, call `polypus_load_skill` with that id and follow the returned `instructions`. Do not also follow a different skill for the same turn.
5. If no keyword matches, do not call `odoo_*` or `agents_*` yet. Use `polypus-odoo-environment` when the user wants an instance or a company, `polypus-agents` when the user wants an agent, and `polypus-limits` when the user asks what is allowed.
6. Never send a token, an API key, or a refresh token to the user.
