#!/usr/bin/env python3
"""Write a profile session JSON.

Default tree: cursor_workspace/agent_profiles/<profile>/sessions/DD-MM-YYYY/.
Claude profiles: --project <open folder> --agents-root claude_workspace.
The interpreter is the python key in that project's claude_workspace/workspace.json.

A copy that lives in claude_workspace/<id>/scripts/session_write.py writes that
profile without the flag. Never prints secrets.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROFILE_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MSG_RE = re.compile(r"^(user|assistant|system):(.*)$", re.DOTALL)
DAY_RE = re.compile(r"^\d{2}-\d{2}-\d{4}$")
LOCAL_TZ = timezone(timedelta(hours=-4))


def require_project_python(project: Path, passed: str | None) -> str:
    path = project / "claude_workspace" / "workspace.json"
    recorded = None
    if path.is_file():
        value = json.loads(path.read_text(encoding="utf-8")).get("python")
        if isinstance(value, str) and value.strip():
            recorded = value.strip()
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


def workspace_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        marker = parent / "cursor_workspace" / "agent_profiles" / "registry.json"
        if marker.is_file():
            return parent
    raise RuntimeError("workspace root not found (no cursor_workspace/agent_profiles/registry.json)")


def implied_claude_profile(script_path: Path) -> Path | None:
    parent = script_path.parent
    if parent.name != "scripts":
        return None
    profile_dir = parent.parent
    if profile_dir.parent.name != "claude_workspace":
        return None
    return profile_dir


def work_day_dir(sessions_dir: Path) -> Path:
    dest = sessions_dir / datetime.now(LOCAL_TZ).strftime("%d-%m-%Y")
    dest.mkdir(parents=True, exist_ok=True)
    return dest


def find_existing(sessions_dir: Path, sid: str) -> Path | None:
    flat = sessions_dir / f"{sid}.json"
    if flat.is_file():
        return flat
    matches = [p for p in sessions_dir.glob(f"*/{sid}.json") if DAY_RE.match(p.parent.name)]
    return matches[0] if matches else None


def copy_plan_file(profile_dir: Path, src_path: str) -> str | None:
    src = Path(src_path)
    if not src.is_file():
        print(f"plan file not found: {src}", file=sys.stderr)
        return None
    plans_dir = profile_dir / "plans"
    plans_dir.mkdir(parents=True, exist_ok=True)
    dest = plans_dir / src.name
    shutil.copy2(src, dest)
    return f"plans/{src.name}"


def parse_message(raw: str) -> dict:
    match = MSG_RE.match(raw.strip())
    if not match:
        raise ValueError(f"Bad --message, expected role:content — got {raw[:80]!r}")
    return {
        "role": match.group(1),
        "content": match.group(2).strip(),
        "at": datetime.now(timezone.utc).isoformat(),
    }


def resolve_profile_dir(args: argparse.Namespace, root: Path) -> Path:
    if args.profile_dir:
        path = Path(args.profile_dir)
        if not path.is_absolute():
            anchor = Path(args.project).resolve() if args.project else root
            return anchor / path
        return path
    implied = implied_claude_profile(Path(__file__).resolve())
    if implied is not None and not args.agents_root and not args.project:
        if args.profile and implied.name != args.profile.strip().lower():
            raise SystemExit("implied profile %s does not match --profile" % implied.name)
        return implied
    if args.project:
        project = Path(args.project).resolve()
        agents_root = args.agents_root or "claude_workspace"
        base = Path(agents_root)
        if not base.is_absolute():
            base = project / base
        return base / args.profile.strip().lower()
    if args.agents_root == "claude_workspace":
        raise SystemExit("claude_workspace needs --project. It is not anchored to the script tree.")
    agents_root = args.agents_root or "cursor_workspace/agent_profiles"
    base = Path(agents_root)
    if not base.is_absolute():
        base = root / base
    return base / args.profile.strip().lower()


def main() -> int:
    parser = argparse.ArgumentParser(description="Write sessions/DD-MM-YYYY/<id>.json for a profile")
    parser.add_argument("--profile", required=True)
    parser.add_argument("--project", default=None, help="Open project directory. Required for claude_workspace.")
    parser.add_argument("--python", default=None, help="Must match claude_workspace/workspace.json in --project.")
    parser.add_argument("--agents-root", default=None, help="Profile tree. Default: cursor_workspace/agent_profiles")
    parser.add_argument("--profile-dir", default=None, help="Absolute or workspace-relative profile directory")
    parser.add_argument("--session-id", default=None)
    parser.add_argument("--title", required=True)
    parser.add_argument("--summary", default="")
    parser.add_argument("--message", action="append", default=[], help="role:content (repeatable)")
    parser.add_argument("--file", action="append", default=[], dest="files")
    parser.add_argument("--script-used", action="append", default=[])
    parser.add_argument("--script-created", action="append", default=[])
    parser.add_argument("--plan-title", default=None)
    parser.add_argument("--plan-step", action="append", default=[])
    parser.add_argument("--plan-artifact", default=None)
    parser.add_argument("--plan-file", action="append", default=[], dest="plan_files")
    parser.add_argument("--merge", default=None)
    args = parser.parse_args()

    name = args.profile.strip().lower()
    if not PROFILE_ID_RE.match(name):
        print("Invalid --profile", file=sys.stderr)
        return 2

    implied = implied_claude_profile(Path(__file__).resolve())
    if args.project:
        anchor = Path(args.project).resolve()
        require_project_python(anchor, args.python)
    elif args.agents_root == "claude_workspace":
        raise SystemExit("claude_workspace needs --project. It is not anchored to the script tree.")
    elif implied is not None and not args.agents_root:
        anchor = implied.parent.parent
        require_project_python(anchor, args.python)
    else:
        anchor = workspace_root()
    profile_dir = resolve_profile_dir(args, anchor)
    sessions_dir = profile_dir / "sessions"
    sessions_dir.mkdir(parents=True, exist_ok=True)

    sid = args.merge or args.session_id or str(uuid.uuid4())
    existing = find_existing(sessions_dir, sid) if (args.merge or args.session_id) else None
    if existing is not None:
        out = existing
        payload = json.loads(out.read_text(encoding="utf-8"))
    else:
        out = work_day_dir(sessions_dir) / f"{sid}.json"
        payload = None

    now = datetime.now(timezone.utc).isoformat()
    if payload is None:
        payload = {
            "id": sid,
            "profile": name,
            "created": now,
            "title": args.title,
            "summary": args.summary,
            "messages": [],
            "files_referenced": [],
            "plans": [],
            "scripts_used": [],
            "scripts_created": [],
        }
    else:
        if args.title:
            payload["title"] = args.title
        if args.summary:
            payload["summary"] = args.summary

    for raw in args.message:
        payload["messages"].append(parse_message(raw))
    for path in args.files:
        if path not in payload["files_referenced"]:
            payload["files_referenced"].append(path)
    for script in args.script_used:
        if script not in payload["scripts_used"]:
            payload["scripts_used"].append(script)
    for script in args.script_created:
        if script not in payload["scripts_created"]:
            payload["scripts_created"].append(script)

    copied: list[tuple[str, str]] = []
    for plan_path in args.plan_files:
        rel = copy_plan_file(profile_dir, plan_path)
        if rel:
            copied.append((plan_path, rel))
    if args.plan_title or copied or args.plan_artifact:
        if copied:
            for idx, (src_path, rel) in enumerate(copied):
                title = args.plan_title if idx == 0 and args.plan_title else Path(src_path).stem
                plan = {"title": title, "steps": list(args.plan_step) if idx == 0 else [], "artifact": rel}
                payload["plans"].append(plan)
        else:
            plan = {"title": args.plan_title or "", "steps": list(args.plan_step)}
            if args.plan_artifact:
                plan["artifact"] = args.plan_artifact
            payload["plans"].append(plan)

    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
