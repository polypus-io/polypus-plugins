#!/usr/bin/env python3
"""Write the profile session when Claude ends a turn.

Reads the Stop / SubagentStop payload on stdin. The session JSON goes in
claude_workspace/<id>/sessions of this project. Does not write anywhere else.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

PROFILE_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
NAME_KEYS = ("agent_name", "subagent_name", "agent_type", "name", "agent_id")
RECENT_SECONDS = 20 * 60
SECRET_MARK = ("fer" + "net:", "pass" + "word")


def find_project(payload: dict) -> Path | None:
    cwd = payload.get("cwd")
    if isinstance(cwd, str) and cwd.strip():
        root = Path(cwd).resolve()
        if (root / "claude_workspace" / "registry.json").is_file():
            return root
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "claude_workspace" / "registry.json").is_file():
            return parent
    return None


def load_profiles(project: Path) -> dict:
    path = project / "claude_workspace" / "registry.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    profiles = data.get("profiles") if isinstance(data, dict) else None
    if not isinstance(profiles, dict):
        return {}
    return {key: value for key, value in profiles.items() if PROFILE_ID_RE.match(key)}


def text_from_content(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(str(block.get("text") or ""))
        return "\n".join(part for part in parts if part)
    return ""


def clean(text: str, limit: int) -> str:
    lowered = text.lower()
    if any(mark in lowered for mark in SECRET_MARK):
        return "(omitted)"
    flat = " ".join(text.split())
    if len(flat) > limit:
        return flat[: limit - 3] + "..."
    return flat


def transcript_messages(path: Path) -> tuple[list[tuple[str, str]], str]:
    messages: list[tuple[str, str]] = []
    raw_parts: list[str] = []
    if not path.is_file():
        return messages, ""
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        raw_parts.append(line)
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        msg = row.get("message") if isinstance(row.get("message"), dict) else row
        if not isinstance(msg, dict):
            continue
        role = msg.get("role") or row.get("type")
        if role not in ("user", "assistant"):
            continue
        text = text_from_content(msg.get("content")).strip()
        if text:
            messages.append((role, text))
    return messages, "\n".join(raw_parts)


def last_role(messages: list[tuple[str, str]], role: str) -> str:
    for item_role, text in reversed(messages):
        if item_role == role:
            return text
    return ""


def named_in_payload(payload: dict, profiles: dict) -> str | None:
    for key in NAME_KEYS:
        value = payload.get(key)
        if isinstance(value, str) and value.strip().lower() in profiles:
            return value.strip().lower()
    return None


def named_in_text(text: str, profiles: dict) -> str | None:
    found = [name for name in profiles if re.search(rf"\b{re.escape(name)}\b", text)]
    if len(found) == 1:
        return found[0]
    return None


def marked_id(project: Path, profiles: dict) -> str | None:
    path = project / "claude_workspace" / ".active-profile"
    if not path.is_file():
        return None
    value = path.read_text(encoding="utf-8").strip().lower()
    if value in profiles:
        return value
    return None


def choose_profile(payload: dict, project: Path, profiles: dict, transcript_text: str) -> str | None:
    event = str(payload.get("hook_event_name") or "")
    from_payload = named_in_payload(payload, profiles)
    from_text = named_in_text(transcript_text, profiles)
    if event == "SubagentStop":
        return from_payload or from_text
    if from_text:
        return from_text
    marked = marked_id(project, profiles)
    if marked:
        return marked
    if len(profiles) == 1:
        return next(iter(profiles))
    return None


def recent_scripts(project: Path, profile: str) -> list[str]:
    folder = project / "claude_workspace" / profile / "scripts"
    if not folder.is_dir():
        return []
    cutoff = time.time() - RECENT_SECONDS
    found: list[str] = []
    for path in folder.iterdir():
        if not path.is_file() or path.name == "session_write.py":
            continue
        if path.suffix.lower() not in {".py", ".ps1", ".sh"}:
            continue
        if path.stat().st_mtime >= cutoff:
            found.append(f"claude_workspace/{profile}/scripts/{path.name}")
    return sorted(found)


def too_soon(project: Path, profile: str) -> bool:
    stamp = project / ".claude" / "hooks" / ".last-close"
    if not stamp.is_file():
        return False
    try:
        previous = json.loads(stamp.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    if previous.get("profile") != profile:
        return False
    try:
        when = float(previous.get("at") or 0)
    except (TypeError, ValueError):
        return False
    return time.time() - when < 15


def remember(project: Path, profile: str) -> None:
    stamp = project / ".claude" / "hooks" / ".last-close"
    stamp.write_text(json.dumps({"profile": profile, "at": time.time()}), encoding="utf-8")


def main() -> int:
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        print("hook payload is not JSON", file=sys.stderr)
        return 0
    if not isinstance(payload, dict):
        return 0
    if payload.get("stop_hook_active") is True:
        return 0

    project = find_project(payload)
    if project is None:
        return 0
    profiles = load_profiles(project)
    if not profiles:
        return 0

    transcript_path = payload.get("agent_transcript_path") or payload.get("transcript_path")
    messages: list[tuple[str, str]] = []
    transcript_text = ""
    if isinstance(transcript_path, str) and transcript_path.strip():
        messages, transcript_text = transcript_messages(Path(transcript_path))

    profile = choose_profile(payload, project, profiles, transcript_text)
    if profile is None:
        return 0
    if too_soon(project, profile):
        return 0

    python_path = project / "claude_workspace" / "workspace.json"
    recorded = None
    if python_path.is_file():
        value = json.loads(python_path.read_text(encoding="utf-8")).get("python")
        if isinstance(value, str) and value.strip():
            recorded = value.strip()
    writer = project / "claude_workspace" / profile / "scripts" / "session_write.py"
    if not recorded or not Path(recorded).is_file() or not writer.is_file():
        print("profile session writer is not available", file=sys.stderr)
        return 0

    user_text = clean(last_role(messages, "user"), 2000) or "Turn closed."
    assistant_text = clean(last_role(messages, "assistant"), 2000) or "Session saved at the end of the message."
    title = clean(user_text, 80) or profile
    summary = clean(assistant_text, 240)
    command = [
        recorded,
        str(writer),
        "--project",
        str(project),
        "--python",
        recorded,
        "--profile",
        profile,
        "--title",
        title,
        "--summary",
        summary,
        "--message",
        f"user:{user_text}",
        "--message",
        f"assistant:{assistant_text}",
        "--script-used",
        ".claude/hooks/close_profile_session.py",
    ]
    for script in recent_scripts(project, profile):
        command.extend(["--script-created", script])
    proc = subprocess.run(command, capture_output=True, text=True)
    if proc.returncode != 0:
        print(proc.stderr.strip() or "session_write failed", file=sys.stderr)
        return 0
    remember(project, profile)
    if proc.stdout.strip():
        print(proc.stdout.strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
