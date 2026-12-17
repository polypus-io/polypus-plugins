# Polypus Plugins

Polypus Plugins connects Claude to the Polypus MCP server. The bundle is Markdown and one remote connector. It does not ship customer data, passwords, API keys, or tokens.

Installing the plugin does not grant access. Each person signs in with OAuth on the connector. An administrator must already have issued that person a Polypus API key and the grants for the Odoo companies and agents they may use. Without those grants the connector answers, and the tool list is empty.

## What runs

The plugin loads nine skills. They tell Claude when to call the connector and when to stop. They do not install packages, add hooks, or start a local server. Three profile skills may run two local Python scripts that only create files under `claude_workspace/`. One skill explains how to connect GitHub at user scope; it does not store a token. The only network call the plugin declares is the HTTPS MCP server in `.mcp.json`.

## What it sends

Claude sends the user's request to that MCP server after the user connects it and completes OAuth. The server then reads or writes Odoo, or sends a task to an agent, only inside that user's grants. The plugin does not send data to any other host.

## What it asks for

It asks the user to connect the Polypus connector and to confirm before any create, update, or delete. It does not ask for a password, an API key inside the chat, or a configuration value in the plugin files. The API key is entered on the Polypus consent page during OAuth, once, and it is not stored in this repository.

## What it will not do

It will not invent an instance host or an agent name: both come from the server. It will not omit the company id, send zero, or retry a rejected call against another company. It will not modify users, companies, groups, views, crons, or other administration models; the server blocks those writes. It will not open a browser and it will not read a mailbox. Those flows are not in this version.

The access token lasts ten minutes. The refresh token lasts thirty days and rotates. Reusing an old refresh token revokes that authorization.

## Skills

- `polypus-start` loads the server skills that match the message before any other Polypus tool.
- `polypus-odoo-environment` lists instances, companies, and the operations each company allows.
- `polypus-odoo-records` searches and reads, and writes only after an explicit confirmation.
- `polypus-agents` lists the agents this user can run, sends one task, and reads that task back.
- `polypus-limits` answers what this user can and cannot do with the current grants.
- `polypus-odoo-profile` creates or lists a working profile on disk. It does not change the Odoo user.
- `polypus-odoo-profile-load` reads that profile before any Odoo or agent tool.
- `polypus-odoo-session` writes the session JSON at the end of the turn.
- `polypus-github-setup` tells the user how to connect GitHub for the repositories named in the active profile. The token is not stored here.
