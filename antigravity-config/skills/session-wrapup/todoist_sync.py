#!/usr/bin/env python3
"""Lightweight Todoist API v1 helper (stdlib only) for session-wrapup."""

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://api.todoist.com/api/v1"

PROJECTS = {
    "work": "6g8V68hP3hp8rXwv",   # BW Work
    "life": "6g9V665h6jccMXgh",   # Life Admin
    "side": "6g9V66GQq872VVPM",   # Side Projects
    "growth": "6g9V66RH7g4Vp5Jm", # Growth
}


def load_token() -> str:
    token = os.environ.get("TODOIST_API_TOKEN", "").strip()
    if token:
        return token
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("TODOIST_API_TOKEN="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    print(
        "ERROR: TODOIST_API_TOKEN not set. Export TODOIST_API_TOKEN or add it to "
        f"{env_path}",
        file=sys.stderr,
    )
    sys.exit(1)


def request(method: str, path: str, payload: dict | None = None):
    token = load_token()
    url = f"{API_BASE}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Authorization": f"Bearer {token}"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        print(f"HTTP {e.code}: {err_body}", file=sys.stderr)
        sys.exit(1)


def resolve_project(project: str | None) -> str | None:
    if not project:
        return None
    return PROJECTS.get(project.lower(), project)


def main():
    parser = argparse.ArgumentParser(description="Todoist API v1 sync helper")
    sub = parser.add_subparsers(dest="cmd", required=True)

    list_p = sub.add_parser("list", help="List active tasks")
    list_p.add_argument("--project", help="Project alias (work/life/side/growth) or project_id")

    add_p = sub.add_parser("add", help="Add a new task")
    add_p.add_argument("content", help="Task title")
    add_p.add_argument("--project", help="Project alias (work/life/side/growth) or project_id")
    add_p.add_argument("--due", help="Natural language due string (e.g. 'tomorrow', '2026-12-20')")
    add_p.add_argument("--priority", type=int, choices=[1, 2, 3, 4], default=1)
    add_p.add_argument("--description", default="")

    close_p = sub.add_parser("close", help="Complete a task by ID")
    close_p.add_argument("task_id", help="Todoist task ID")

    args = parser.parse_args()
    if args.cmd == "list":
        pid = resolve_project(args.project)
        path = "/tasks" + (f"?project_id={urllib.parse.quote(pid)}" if pid else "")
        res = request("GET", path)
        tasks = res.get("results", res) if isinstance(res, dict) else res
        for t in tasks:
            due = (t.get("due") or {}).get("string", "")
            print(f"[{t['id']}] (P{t.get('priority', 1)}) {t['content']}" + (f" | due: {due}" if due else ""))
    elif args.cmd == "add":
        payload = {"content": args.content, "priority": args.priority}
        pid = resolve_project(args.project)
        if pid:
            payload["project_id"] = pid
        if args.due:
            payload["due_string"] = args.due
        if args.description:
            payload["description"] = args.description
        res = request("POST", "/tasks", payload)
        print(f"Created task [{res['id']}]: {res['content']}")
    elif args.cmd == "close":
        request("POST", f"/tasks/{args.task_id}/close")
        print(f"Closed task [{args.task_id}]")


if __name__ == "__main__":
    main()
