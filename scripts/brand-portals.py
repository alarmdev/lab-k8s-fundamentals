#!/usr/bin/env python3
"""Preview/apply/rollback only title and logo on selected TrainingPortal objects."""
import argparse
import base64
import json
import pathlib
import subprocess
import sys
import tempfile
import os
from datetime import datetime, timezone
ROOT = pathlib.Path(__file__).resolve().parent.parent
TYPE = "trainingportals.training.educates.dev"
FRIENDLY_NAMES = {
    "kfd-labs": "Kubernetes Fundamentals",
    "cfd-labs": "Container Fundamentals",
    "cka-labs": "CKA Fundamentals",
    "cka-portal-2": "CKA Practice",
    "educates-cli": "Workshop Authoring",
    "chatgpt": "ChatGPT Labs",
    "spring-labs": "Spring Labs",
    "kloudkode-fundamentals-test": "Kubernetes Fundamentals (Test)",
}

def kubectl(context, *args):
    return subprocess.check_output(["kubectl", "--context", context, *args], text=True)

def patch(context, name, values, resource_version=None, dry=False):
    body = {"spec": {"portal": values}}
    if resource_version:
        body["metadata"] = {"resourceVersion": resource_version}
    command = ["patch", TYPE, name, "--type=merge", "-p", json.dumps(body)]
    if dry:
        command.append("--dry-run=server")
    return kubectl(context, *command)

def fetch(context):
    return json.loads(kubectl(context, "get", TYPE, "-o", "json"))["items"]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", required=True)
    targets = parser.add_mutually_exclusive_group(required=True)
    targets.add_argument("--portal", action="append", help="Repeat for additional portals.")
    targets.add_argument("--all", action="store_true")
    targets.add_argument("--restore", type=pathlib.Path, help="Restore title/logo from a backup.")
    parser.add_argument("--apply", action="store_true", help="Default is preview only.")
    args = parser.parse_args()
    data = {x["metadata"]["name"]: x for x in fetch(args.context)}
    if args.restore:
        backup = json.loads(args.restore.read_text())
        if backup["context"] != args.context:
            parser.error("Backup context differs; refusing to restore.")
        wanted = backup["portals"]
    else:
        names = sorted(data) if args.all else args.portal
        logo = (ROOT / "branding/portal-logo.base64").read_text().strip()
        base64.b64decode(logo, validate=True)
        wanted = {name: {
            "title": "KloudKode Labs | " + FRIENDLY_NAMES.get(name, name.replace("-", " ").title()),
            "logo": "data:image/png;base64," + logo,
        } for name in names}
    missing = set(wanted) - set(data)
    if missing:
        parser.error("Not found: " + ", ".join(sorted(missing)))
    previous = {}
    # Validate every change against the API before modifying anything.
    for name, values in wanted.items():
        portal = data[name].get("spec", {}).get("portal", {})
        previous[name] = {key: portal.get(key) for key in ("title", "logo")}
        print(f"{name}: {portal.get('title', '(default)')} -> {values.get('title', '(default)')}")
        patch(args.context, name, values, data[name]["metadata"]["resourceVersion"], dry=True)
    if not args.apply:
        print("Dry run complete; not modified. Use --apply to make the changes.")
        return
    # Only store the two branding fields, never portal credentials or complete YAML.
    backup_dir = pathlib.Path.home() / ".kloudkode-branding-backup"
    backup_dir.mkdir(mode=0o700, exist_ok=True)
    os.chmod(backup_dir, 0o700)
    fd, pathname = tempfile.mkstemp(prefix="portals-", suffix=".json", dir=backup_dir)
    with os.fdopen(fd, "w") as output:
        json.dump({"context": args.context, "portals": previous}, output, indent=2)
    print("Rollback file:", pathname, flush=True)
    for name, values in wanted.items():
        patch(args.context, name, values, data[name]["metadata"]["resourceVersion"])
        print("Updated:", name, flush=True)
if __name__ == "__main__":
    main()
