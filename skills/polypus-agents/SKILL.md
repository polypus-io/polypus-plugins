---
name: polypus-agents
description: Work with Polypus agents. Use when the user wants to see which agents they can run, send a task to an agent, or read the result of a task they already sent.
---

The agent name comes from the server. Do not invent one.

1. Call `agents_list`. If it is missing, this user cannot run agents. Say that and stop.
2. Match the user's words to `name` or an alias in that list. If nothing matches, show the names and ask. Do not submit.
3. To send work, call `agents_submit` with `agent` and `text`. Leave `wait` false unless the user asked to wait. Keep the returned `task_id`.
4. Call `agents_get` with that `task_id` to read the task. States are `queued`, `running`, `finished`, and `error`. A task that is still queued or running is not a failure.
5. `agents_get` only returns tasks this user sent. If the id is refused, say it is not in this user's tasks.
6. Reply with the agent name, the state, and the text. Do not paste bridge URLs or tokens.
