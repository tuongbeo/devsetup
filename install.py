#!/usr/bin/env python3
"""Thêm dev-kit vào một project: ghi .claude/settings.json, giữ nguyên các mục khác.

Dùng: python3 install.py <thư-mục-project> [--repo owner/tên | --path /đường/dẫn/kit]
"""
import argparse
import json
import pathlib
import re
import subprocess

KIT = pathlib.Path(__file__).resolve().parent
UPSTREAM = {
    "superpowers": ["superpowers-marketplace", "claude-plugins-official"],
    "ponytail": ["ponytail"],
    "caveman": ["caveman"],
}


def origin_repo():
    r = subprocess.run(["git", "-C", str(KIT), "remote", "get-url", "origin"], capture_output=True, text=True)
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", r.stdout.strip())
    return m.group(1) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project", type=pathlib.Path)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--repo")
    g.add_argument("--path")
    a = ap.parse_args()
    if not a.project.is_dir():
        ap.error(f"không có thư mục {a.project}")
    if a.repo and not re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo):
        ap.error(f"--repo phải có dạng owner/tên, nhận {a.repo!r}")
    if a.path and not (pathlib.Path(a.path) / ".claude-plugin" / "marketplace.json").is_file():
        ap.error(f"{a.path} không phải thư mục kit")
    repo = a.repo or (None if a.path else origin_repo())
    if repo:
        source = {"source": "github", "repo": repo}
    elif a.path:
        source = {"source": "directory", "path": str(pathlib.Path(a.path).resolve())}
    else:
        ap.error("kit chưa có remote GitHub, truyền --repo hoặc --path")

    target = a.project / ".claude" / "settings.json"
    settings = json.loads(target.read_text()) if target.exists() else {}
    market = json.loads((KIT / ".claude-plugin" / "marketplace.json").read_text())
    name = market["name"]

    settings.setdefault("extraKnownMarketplaces", {})[name] = {"source": source}
    enabled = settings.setdefault("enabledPlugins", {})
    before = dict(enabled)
    for p in market["plugins"]:
        enabled.setdefault(f"{p['name']}@{name}", True)
        # tắt bản cài từ marketplace gốc (nếu có) để hook không chạy hai lần
        if p["name"] != "kit":
            origins = set(UPSTREAM.get(p["name"]) or [
                "claude-plugins-official" if "claude-plugins-official" in p["source"]["url"] else "trailofbits"])
            origins |= {k.split("@", 1)[1] for k in before if k.startswith(p["name"] + "@")} - {name}
            for origin in sorted(origins):
                enabled[f"{p['name']}@{origin}"] = False
    env = settings.setdefault("env", {})
    for key, value in {
        "PONYTAIL_DEFAULT_MODE": "full",
        "CAVEMAN_DEFAULT_MODE": "caveman",
        "PONYTAIL_SUBAGENT_MATCHER": "^(general-purpose|claude)$",
        "CAVEMAN_SUBAGENT_MATCHER": "^(general-purpose|claude)$",
    }.items():
        env.setdefault(key, value)
    for key, old in before.items():
        if enabled[key] != old:
            print(f"Đổi {key}: {old} -> {enabled[key]}")
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n")
    print(f"Đã ghi {target}. Xem lại rồi commit file này.")


if __name__ == "__main__":
    main()
