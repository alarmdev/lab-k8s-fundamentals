#!/usr/bin/env python3
"""Preview/apply and restore theme CSS/JS on an explicitly selected Educates source secret."""
import argparse
import base64
import json
import os
import pathlib
import subprocess
import tempfile

# Only known theme keys. Existing custom CSS and JS are preserved.
CSS = """.navbar.bg-dark, .navbar.bg-primary { background-color: #0f172a !important; }
.btn-primary { background-color: #2563eb; border-color: #2563eb; }
.btn-primary:hover { background-color: #1d4ed8; border-color: #1d4ed8; }
"""
JS = r"""(() => {
  const brand = () => {
    if (!document.title.startsWith("KloudKode")) {
      document.title = "KloudKode Labs | " + document.title.replace(/^Educates\s*[-|:]?\s*/i, "");
    }
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", brand);
  else brand();
})();
"""
START = "/* --- KloudKode theme start --- */"
END = "/* --- KloudKode theme end --- */"
ADDITIONS = {
    "training-portal.css": CSS,
    "training-portal.js": JS,
    "workshop-dashboard.css": CSS,
    "workshop-dashboard.js": JS,
    "workshop-instructions.css": "body { font-family: system-ui, sans-serif; }\na { color: #2563eb; }\n",
}
def run(ctx, *args):
    return subprocess.check_output(["kubectl", "--context", ctx, *args], text=True)
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", required=True)
    parser.add_argument("--namespace", default="educates")
    select = parser.add_mutually_exclusive_group(required=True)
    select.add_argument("--discover", action="store_true")
    select.add_argument("--theme")
    select.add_argument("--restore", type=pathlib.Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    copiers = json.loads(run(args.context, "get", "secretcopiers.secrets.educates.dev", "-o", "json"))["items"]
    sources = {}
    for item in copiers:
        name = item["metadata"]["name"]
        if "website-theme" not in name:
            continue
        for rule in item.get("spec", {}).get("rules", []):
            source = rule.get("sourceSecret", {})
            if source.get("namespace") == args.namespace and source.get("name"):
                sources.setdefault(source["name"], []).append(name)
    if args.discover:
        for name, consumers in sorted(sources.items()):
            print(f"{args.namespace}/{name}: {len(consumers)} website theme copier rule(s)")
        return
    restore = json.loads(args.restore.read_text()) if args.restore else None
    if restore and (restore["context"] != args.context or restore["namespace"] != args.namespace):
        parser.error("Backup context/namespace mismatch.")
    name = restore["theme"] if restore else args.theme
    if name not in sources:
        parser.error("Not a theme source used by Educates website-theme copiers. Use --discover.")
    secret = json.loads(run(args.context, "-n", args.namespace, "get", "secret", name, "-o", "json"))
    old = secret.get("data", {})
    previous = {key: old.get(key) for key in ADDITIONS}
    desired = {}
    if restore:
        desired = restore["data"]
        if set(desired) != set(ADDITIONS):
            parser.error("Unexpected backup keys.")
    else:
        for key, addition in ADDITIONS.items():
            text = base64.b64decode(old.get(key, "")).decode()
            if START in text or END in text:
                if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
                    parser.error("Malformed branding marker in " + key)
                prefix, rest = text.split(START, 1)
                _, suffix = rest.split(END, 1)
                text = prefix.rstrip() + "\n" + suffix.lstrip()
            text = text.rstrip() + "\n\n" + START + "\n" + addition + END + "\n"
            desired[key] = base64.b64encode(text.encode()).decode()
    body = {"metadata": {"resourceVersion": secret["metadata"]["resourceVersion"]}, "data": desired}
    cmd = ["-n", args.namespace, "patch", "secret", name, "--type=merge", "-p", json.dumps(body)]
    run(args.context, *cmd, "--dry-run=server")
    print(f"Theme {args.namespace}/{name}; {len(sources[name])} website-theme copier rule(s); keys: {', '.join(desired)}")
    if not args.apply:
        print("Dry run only. Re-run with --apply to update source theme. Installer-managed data may be reconciled.")
        return
    backup_dir = pathlib.Path.home() / ".kloudkode-branding-backup"
    backup_dir.mkdir(mode=0o700, exist_ok=True)
    os.chmod(backup_dir, 0o700)
    fd, filename = tempfile.mkstemp(prefix="theme-", suffix=".json", dir=backup_dir)
    with os.fdopen(fd, "w") as fh:
        json.dump({"context": args.context, "namespace": args.namespace, "theme": name, "data": previous}, fh)
    print("Rollback file:", filename, flush=True)
    run(args.context, *cmd)
    print("Updated. Allow SecretCopier to propagate; verify with a new session.")
if __name__ == "__main__":
    main()
