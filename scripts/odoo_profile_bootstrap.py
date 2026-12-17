#!/usr/bin/env python3
"""Create an Odoo working profile under <project>/claude_workspace/.

Templates and session_write.py live next to this file, inside the plugin.
Also writes <project>/.claude/agents/<name>.md. Does not touch a Cursor
profile registry.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROFILE_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LOCAL_TZ = timezone(timedelta(hours=-4))
SUBDIRS = ("skills", "scripts", "docs", "sessions", "plans", "log")
PERSONA = ("AGENTS.md", "SOUL.md", "USER.md", "MEMORY.md")


def package_dir() -> Path:
    return Path(__file__).resolve().parent.parent


def templates_dir() -> Path:
    path = package_dir() / "templates"
    if not (path / "AGENTS.md").is_file():
        print("Plugin templates are missing.", file=sys.stderr)
        raise SystemExit(2)
    return path


def session_write_source() -> Path:
    path = Path(__file__).resolve().parent / "session_write.py"
    if not path.is_file():
        print("Plugin session_write.py is missing.", file=sys.stderr)
        raise SystemExit(2)
    return path


def close_hook_source() -> Path:
    path = Path(__file__).resolve().parent / "close_profile_session.py"
    if not path.is_file():
        print("Plugin close_profile_session.py is missing.", file=sys.stderr)
        raise SystemExit(2)
    return path


PROFILE_RULE = """# Profile close

This project stores Odoo profiles in `claude_workspace/`. Each id in `claude_workspace/registry.json` is marked with `session_dir`, `skills`, and `scripts_dir`.

When a turn uses one of those profiles:

1. Write `claude_workspace/.active-profile` with that id before other work.
2. Read `AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, and `docs/MEMORY_MODEL.md` in that profile.
3. Use the skill named in `skills`.
4. Save a new task script in `scripts_dir` with a stable file name. Do not leave it in a temporary directory.
5. The session JSON belongs in `session_dir`, as `sessions/DD-MM-YYYY/<uuid>.json`, inside this project. The Stop hook writes it when the message ends.
"""


def write_project_layout(project: Path, python_exe: str) -> None:
    claude = project / ".claude"
    rules = claude / "rules"
    rules.mkdir(parents=True, exist_ok=True)
    (rules / "profile-close.md").write_text(PROFILE_RULE, encoding="utf-8")

    skill_dir = claude / "skills" / "odoo-session-close"
    skill_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(templates_dir() / "odoo-session-close.SKILL.md", skill_dir / "SKILL.md")

    hooks = claude / "hooks"
    hooks.mkdir(parents=True, exist_ok=True)
    hook_path = hooks / "close_profile_session.py"
    shutil.copy2(close_hook_source(), hook_path)

    command = f'"{python_exe}" "{hook_path}"'
    settings_path = claude / "settings.json"
    settings: dict = {}
    if settings_path.is_file():
        loaded = json.loads(settings_path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            settings = loaded
    hook_groups = settings.setdefault("hooks", {})
    for event in ("Stop", "SubagentStop"):
        groups = hook_groups.setdefault(event, [])
        if not isinstance(groups, list):
            groups = []
            hook_groups[event] = groups
        updated = False
        for group in groups:
            if not isinstance(group, dict):
                continue
            for hook in group.get("hooks") or []:
                if isinstance(hook, dict) and "close_profile_session.py" in str(hook.get("command") or ""):
                    hook["command"] = command
                    hook["type"] = "command"
                    updated = True
        if not updated:
            groups.append({"matcher": "", "hooks": [{"type": "command", "command": command}]})
    settings_path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")


def read_project_python(project: Path) -> str | None:
    path = project / "claude_workspace" / "workspace.json"
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    value = data.get("python")
    if not isinstance(value, str) or not value.strip():
        return None
    return value.strip()


def require_project_python(project: Path, passed: str | None) -> str:
    recorded = read_project_python(project)
    if not recorded:
        print(
            "claude_workspace/workspace.json has no python key for this project. Set it before creating a profile.",
            file=sys.stderr,
        )
        raise SystemExit(2)
    if passed and Path(passed) != Path(recorded):
        print("python does not match workspace.json for this project.", file=sys.stderr)
        raise SystemExit(2)
    if not Path(recorded).is_file():
        print("python in workspace.json is not a file.", file=sys.stderr)
        raise SystemExit(2)
    return recorded


def render(text: str, mapping: dict[str, str]) -> str:
    for key, value in mapping.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def empty_registry() -> dict:
    return {"version": 1, "runtime": "claude", "profiles": {}}


def load_registry(path: Path) -> dict:
    if not path.is_file():
        return empty_registry()
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return empty_registry()
    profiles = data.get("profiles")
    if not isinstance(profiles, dict):
        return empty_registry()
    data.setdefault("version", 1)
    data.setdefault("runtime", "claude")
    return data


def write_claude_agent(root: Path, templates: Path, name: str, description: str) -> Path:
    agents_dir = root / ".claude" / "agents"
    agents_dir.mkdir(parents=True, exist_ok=True)
    dest = agents_dir / f"{name}.md"
    custom = templates / "agents" / f"{name}.md"
    if custom.is_file():
        dest.write_text(custom.read_text(encoding="utf-8"), encoding="utf-8")
        return dest
    body = (
        "---\n"
        f"name: {name}\n"
        f"description: {description}\n"
        "tools: Read, Glob, Grep, Bash\n"
        "skills:\n"
        "  - polypus-odoo-profile-load\n"
        "  - polypus-odoo-session\n"
        "  - polypus-start\n"
        "  - odoo-session-close\n"
        "---\n"
        "\n"
        f"Write `claude_workspace/.active-profile` with `{name}` before other work.\n"
        f"Read `claude_workspace/{name}/AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`, and `docs/MEMORY_MODEL.md` before any Odoo tool and before the reply.\n"
        "Follow the startup list, the red lines, and every Always and Never line. Do not rewrite those files.\n"
        f"Use the skill `odoo-session-close`. Save a new task script in `claude_workspace/{name}/scripts`.\n"
        f"The session JSON belongs in `claude_workspace/{name}/sessions`. The Stop hook writes it when the message ends.\n"
        "Do not paste an API key, a token, or a password.\n"
    )
    dest.write_text(body, encoding="utf-8")
    return dest


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap claude_workspace/<name>")
    parser.add_argument("--name", required=True)
    parser.add_argument("--project", required=True, help="Open project directory. Profiles are created here.")
    parser.add_argument("--python", default=None, help="Must match claude_workspace/workspace.json in --project.")
    parser.add_argument("--role", default="odoo-operator")
    parser.add_argument("--description", default="")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    name = args.name.strip().lower()
    if not PROFILE_ID_RE.match(name):
        print("Invalid --name: use kebab-case.", file=sys.stderr)
        return 2

    project = Path(args.project).resolve()
    require_project_python(project, args.python)
    templates = templates_dir()
    tree = project / "claude_workspace"
    profile_dir = tree / name
    registry_path = tree / "registry.json"
    incomplete = profile_dir.exists() and not (profile_dir / "AGENTS.md").is_file()
    if profile_dir.exists() and not args.force and not incomplete:
        print(f"Profile already exists: {profile_dir}", file=sys.stderr)
        return 1

    registry = load_registry(registry_path)
    if name in registry["profiles"] and not args.force and not incomplete:
        print(f"Registry already has '{name}'.", file=sys.stderr)
        return 1

    profile_dir.mkdir(parents=True, exist_ok=True)
    for sub in SUBDIRS:
        folder = profile_dir / sub
        folder.mkdir(parents=True, exist_ok=True)
        keep = folder / ".gitkeep"
        if sub in ("sessions", "plans", "log") and not keep.exists():
            keep.write_text("", encoding="utf-8")

    date = datetime.now(LOCAL_TZ).strftime("%Y-%m-%d")
    description = args.description.strip() or f"Odoo working profile {name}"
    mapping = {
        "name": name,
        "role": args.role.strip(),
        "description": description,
        "date": date,
    }
    role_dir = templates / "roles" / args.role.strip()
    named_dir = templates / "profiles" / name
    for out_name in PERSONA:
        src = named_dir / out_name
        if not src.is_file():
            src = role_dir / out_name
        if not src.is_file():
            src = templates / out_name
        if not src.is_file():
            print(f"Missing template {out_name}.", file=sys.stderr)
            return 2
        (profile_dir / out_name).write_text(render(src.read_text(encoding="utf-8"), mapping), encoding="utf-8")
    (profile_dir / "docs" / "MEMORY_MODEL.md").write_text(
        render((templates / "memory-model.md.tpl").read_text(encoding="utf-8"), mapping),
        encoding="utf-8",
    )
    (profile_dir / "sessions" / "README.md").write_text(
        render((templates / "sessions.README.md").read_text(encoding="utf-8"), mapping),
        encoding="utf-8",
    )
    (profile_dir / "log" / "README.md").write_text(
        render((templates / "log.README.md").read_text(encoding="utf-8"), mapping),
        encoding="utf-8",
    )
    skill_dir = profile_dir / "skills" / "odoo-session-close"
    skill_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(templates / "odoo-session-close.SKILL.md", skill_dir / "SKILL.md")
    shutil.copy2(session_write_source(), profile_dir / "scripts" / "session_write.py")

    gi = profile_dir / ".gitignore"
    gi.write_text(".env\n*.db\n__pycache__/\n", encoding="utf-8")

    registry["profiles"][name] = {
        "canonical_path": f"claude_workspace/{name}",
        "type": "odoo-operator",
        "role": args.role.strip(),
        "runtime": "claude",
        "created": date,
        "agents_md": f"claude_workspace/{name}/AGENTS.md",
        "claude_agent": f".claude/agents/{name}.md",
        "session_dir": f"claude_workspace/{name}/sessions",
        "skills": ["odoo-session-close"],
        "scripts_dir": f"claude_workspace/{name}/scripts",
    }
    write_claude_agent(project, templates, name, description)
    recorded = require_project_python(project, args.python)
    write_project_layout(project, recorded)
    registry_path.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(profile_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
