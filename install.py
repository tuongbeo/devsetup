#!/usr/bin/env python3
"""Thêm dev-kit vào một project: ghi .claude/settings.json, giữ nguyên các mục khác.

Dùng: python3 install.py <thư-mục-project> [--repo owner/tên | --path /đường/dẫn/kit]
      python3 install.py <thư-mục-project> --cloud   (chép thẳng vào project, chạy được trên cloud)
      python3 install.py --user                      (cài vào ~/.claude, dùng cho setup script)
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


def vendor(claude_dir, script_dir):
    """Chép quy tắc, cổng chặn và dev-flow vào thư mục .claude, không cần marketplace.

    script_dir là đường dẫn tới claude_dir như shell/hook sẽ thấy.
    """
    plugin = KIT / "plugins" / "kit"
    gate = f"{script_dir}/hooks/review-gate.py"
    rules = (plugin / "rules.md").read_text().replace('"__GATE__"', f'"{gate}"').replace("/kit:dev-flow", "/dev-flow")
    rules += "\nSkill nào ở bảng trên chưa cài thì dùng `code-review` có sẵn và ghi rõ đã bỏ qua gì.\n\n"
    rules += (plugin / "rules-background.md").read_text()
    skill = (plugin / "skills" / "dev-flow" / "SKILL.md").read_text()
    skill = skill.replace("/kit:dev-flow", "/dev-flow").replace(" của plugin `kit`", "")

    settings_file = claude_dir / "settings.json"
    settings = json.loads(settings_file.read_text()) if settings_file.exists() else {}
    command = f'python3 -I "{gate}"'
    hooks = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    if not any(h.get("command") == command for entry in hooks for h in entry.get("hooks", [])):
        hooks.append({"matcher": "Bash", "hooks": [{"type": "command", "command": command, "timeout": 20}]})

    # ~/.claude đọc CLAUDE.md, còn project đọc .claude/rules/ (không đụng CLAUDE.md của repo)
    user = claude_dir == pathlib.Path.home() / ".claude"
    rules_file = claude_dir / ("CLAUDE.md" if user else "rules/dev-kit.md")
    if user and rules_file.exists() and rules_file.read_text() != rules:
        print(f"Giữ nguyên {rules_file} đã có, không ghi quy tắc")
        rules_file = None
    for target, text in [
        (rules_file, rules),
        (claude_dir / "skills" / "dev-flow" / "SKILL.md", skill),
        (claude_dir / "hooks" / "review-gate.py", (plugin / "hooks" / "review-gate.py").read_text()),
        (settings_file, json.dumps(settings, indent=2, ensure_ascii=False) + "\n"),
    ]:
        if target:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
    print(f"Đã ghi vào {claude_dir}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project", type=pathlib.Path, nargs="?")
    ap.add_argument("--cloud", action="store_true")
    ap.add_argument("--user", action="store_true")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--repo")
    g.add_argument("--path")
    a = ap.parse_args()
    if a.user:
        return vendor(pathlib.Path.home() / ".claude", "$HOME/.claude")
    if a.project is None or not a.project.is_dir():
        ap.error(f"không có thư mục {a.project}")
    if a.cloud:
        return vendor(a.project / ".claude", "$CLAUDE_PROJECT_DIR/.claude")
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
