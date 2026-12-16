---
name: polypus-github-setup
description: Connect the GitHub MCP so a profile can read the repositories it names before a code opinion. Use when that MCP is missing or the user asks to connect GitHub.
---

The token stays on this machine, at user scope. Do not write it into the plugin, into `.mcp.json`, into a profile file, or into the chat.

1. Read the active profile `profile.md`. The repositories to grant are the ones that file lists. If none are listed, stop and say so.
2. Tell the user to create a fine-grained GitHub personal access token with read access to those repositories only.
3. The user connects the GitHub remote connector in Claude settings, at user scope. The transport is HTTP. The URL is `https://api.githubcopilot.com/mcp/`. The header name is Authorization and the value is their token. They type the token themselves. Do not write it into the plugin, into a profile file, or into the chat.
4. After they confirm it is connected, use the GitHub MCP to read the files the profile names before any opinion about that code. If the call fails, stop. Do not invent a path.
