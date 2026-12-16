# Sessions — {{name}}

One JSON per substantive turn: `sessions/DD-MM-YYYY/<uuid>.json`.

Day folder uses the operator clock, Chile, UTC−4. Do not write new JSON at the `sessions/` root.

Tool: `scripts/session_write.py` in this profile, or `session_write.py --project <open project> --agents-root claude_workspace --profile {{name}}`. The interpreter is the `python` key in `claude_workspace/workspace.json`.
