#!/usr/bin/env python3
"""Thêm devsetup vào một project: ghi .claude/settings.json, giữ nguyên các mục khác.

Dùng: python3 install.py <thư-mục-project> [--repo owner/tên | --path /đường/dẫn/devsetup]
      python3 install.py <thư-mục-project> --ui web,ios,android   (thêm bộ thiết kế giao diện)
      python3 install.py <thư-mục-project> --cloud   (chép thẳng vào project, chạy được trên cloud)
      python3 install.py --user                      (cài vào ~/.claude, dùng cho setup script)
"""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
UPSTREAM = {
    "superpowers": ["superpowers-marketplace", "claude-plugins-official"],
    "ponytail": ["ponytail"],
    "caveman": ["caveman"],
    "claude-mem": ["thedotmack"],
    "impeccable": ["impeccable"],
    "emil": ["emilkowalski"],
    "ui-ux-pro-max": ["ui-ux-pro-max-skill"],
}
UI_PLATFORMS = ("web", "ios", "android")
HOOK = ".claude/hooks/session-start.sh"
# sha256 các bản HOOK devsetup đã phát hành: gặp chúng thì ghi đè. Đổi HOOK thì thêm hash bản cũ vào đây.
OLD_HOOKS = {
    "851c61a9ee92acadb17db2513bc518e729455b48b70bae1db6fb7870a1d38fa1",
    "38b3771b4af649adfa3623c9a68bb35c9c0444f92a4d79e84a262198e5aea4c2",
    "bec2585e5e7670c578ae89d42d1bb1bb0044c62ff04f4a234e4dcd19a6baa331",
    "fa9e77a601711953cd12d6b80d45026fa146575165c31883c00dcfc7a47b4910",
    "6d77fcbffba1bde6dbd50fc0cb87c2c39841533f97b63bb91b0ba8d466f2b3fb",
}


def origin_repo():
    r = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"], capture_output=True, text=True)
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", r.stdout.strip())
    return m.group(1) if m else None


def vendor(claude_dir, script_dir, rules_dir):
    """Chép quy tắc, cổng chặn vào thư mục .claude, không cần marketplace.

    script_dir là đường dẫn tới claude_dir như hook thấy, rules_dir là như tool Bash thấy
    (CLAUDE_PROJECT_DIR chỉ có trong hook).
    """
    plugin = ROOT / "plugins" / "devsetup"
    gate = f"{script_dir}/hooks/review-gate.py"
    rules = (plugin / "rules.md").read_text(encoding="utf-8").replace("__GATE__", f"{rules_dir}/hooks/review-gate.py")
    # bản chép thẳng không có profile giao diện và skill build, release nên bỏ các mục này
    rules = re.sub(r"## (Giao diện|Release|Khi tôi chạy `/devsetup:build`)\n.*?(?=\n## )\n", "", rules, flags=re.S)
    rules = re.sub(r" Ngoại lệ: các skill mà mục \"Quy trình giao diện\".*", "", rules)
    rules += "\nSkill nào ở bảng trên chưa cài thì dùng `code-review` có sẵn và ghi rõ đã bỏ qua gì.\n\n"
    rules += (plugin / "rules-background.md").read_text(encoding="utf-8")

    settings_file = claude_dir / "settings.json"
    settings = json.loads(settings_file.read_text(encoding="utf-8")) if settings_file.exists() else {}
    # thiếu file (bị gitignore, đổi nhánh) thì bỏ qua: python thoát mã 2 sẽ chặn mọi lệnh Bash
    command = f'[ ! -f "{gate}" ] || python3 -I "{gate}"'
    hooks = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    if not any(h.get("command") == command for entry in hooks for h in entry.get("hooks", [])):
        hooks.append({"matcher": "Bash", "hooks": [{"type": "command", "command": command, "timeout": 20}]})

    written = [
        (claude_dir / "rules" / "devsetup.md", rules),
        (claude_dir / "hooks" / "review-gate.py", (plugin / "hooks" / "review-gate.py").read_text(encoding="utf-8")),
        (settings_file, json.dumps(settings, indent=2, ensure_ascii=False) + "\n"),
    ]
    for target, text in written:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    print(f"Đã ghi vào {claude_dir}")
    ignored = subprocess.run(["git", "-C", str(claude_dir), "check-ignore", *[str(t) for t, _ in written]],
                             capture_output=True, text=True).stdout.strip()
    if ignored:
        print(f"CẢNH BÁO: .gitignore bỏ qua các file sau, cloud sẽ không có:\n{ignored}")


def main():
    for stream in (sys.stdout, sys.stderr):  # console Windows không phải UTF-8 làm print tiếng Việt lỗi
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("project", type=pathlib.Path, nargs="?")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--repo")
    g.add_argument("--path")
    g.add_argument("--cloud", action="store_true")
    g.add_argument("--user", action="store_true")
    ap.add_argument("--ui", metavar="web,ios,android", help="sản phẩm có giao diện trên các platform này")
    a = ap.parse_args()
    platforms = [x.strip() for x in a.ui.split(",") if x.strip()] if a.ui is not None else []
    if a.ui is not None and (not platforms or set(platforms) - set(UI_PLATFORMS)):
        ap.error(f"--ui nhận {','.join(UI_PLATFORMS)}, không nhận {a.ui!r}")
    if a.ui is not None and (a.cloud or a.user):
        ap.error("--ui cần plugin, không dùng chung với --cloud hoặc --user")
    if a.user:
        if a.project:
            ap.error("--user không nhận thư mục project")
        return vendor(pathlib.Path.home() / ".claude", "$HOME/.claude", "$HOME/.claude")
    if a.project is None or not a.project.is_dir():
        ap.error(f"không có thư mục {a.project}")
    if a.cloud:
        return vendor(a.project / ".claude", "$CLAUDE_PROJECT_DIR/.claude",
                      "$(git rev-parse --show-toplevel)/.claude")
    if a.repo and not re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo):
        ap.error(f"--repo phải có dạng owner/tên, nhận {a.repo!r}")
    if a.path and not (pathlib.Path(a.path) / ".claude-plugin" / "marketplace.json").is_file():
        ap.error(f"{a.path} không phải thư mục devsetup")
    repo = a.repo or (None if a.path else origin_repo())
    if repo:
        source = {"source": "github", "repo": repo}
    elif a.path:
        source = {"source": "directory", "path": str(pathlib.Path(a.path).resolve())}
    else:
        ap.error("devsetup chưa có remote GitHub, truyền --repo hoặc --path")

    if (a.project / ".claude" / "rules" / "devsetup.md").exists():
        ap.error("project đang dùng bản chép thẳng, chạy lại với --cloud")
    hook = a.project / HOOK
    source_hook = (ROOT / HOOK).read_bytes()
    if hook.exists():
        found = hook.read_bytes().replace(b"\r\n", b"\n")
        if found != source_hook.replace(b"\r\n", b"\n") and hashlib.sha256(found).hexdigest() not in OLD_HOOKS:
            ap.error(f"{hook} đã có và không phải bản của devsetup, chưa ghi file nào. Đổi tên nó, đăng ký lại "
                     "trong settings.json, rồi chạy lại.")
    target = a.project / ".claude" / "settings.json"
    settings = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    name = market["name"]

    markets = settings.setdefault("extraKnownMarketplaces", {})
    markets[name] = {"source": source}
    enabled = settings.setdefault("enabledPlugins", {})
    for old, new in market.get("renames", {}).items():
        if f"{old}@{name}" in enabled:
            enabled.setdefault(f"{new}@{name}", enabled.pop(f"{old}@{name}"))  # tên mới đã có thì giữ
            print(f"Đổi tên {old}@{name} -> {new}@{name}")
    before = dict(enabled)
    ui_on = platforms or settings.get("env", {}).get("DEVSETUP_UI")  # cập nhật không cần lặp --ui
    for p in market["plugins"]:
        if p.get("category") == "ui" and not ui_on:
            continue
        key = f"{p['name']}@{name}"
        if p.get("category") == "ui" and platforms:
            enabled[key] = True  # gõ --ui là muốn bật lại
        enabled.setdefault(key, True)
        # tắt bản cài từ marketplace gốc (nếu có) để hook không chạy hai lần
        if isinstance(p["source"], dict):  # plugin của devsetup không có bản gốc
            url = p["source"]["url"]
            origins = set(UPSTREAM.get(p["name"], []))
            origins |= {m for m in ("claude-plugins-official", "trailofbits") if m in url}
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
    if platforms:
        # chạy lại với platform khác thì cộng thêm
        chosen = set(platforms) | set(env.get("DEVSETUP_UI", "").split(","))
        env["DEVSETUP_UI"] = ",".join(p for p in UI_PLATFORMS if p in chosen)
        env.setdefault("IMPECCABLE_NO_UPDATE_CHECK", "1")
        env.setdefault("DO_NOT_TRACK", "1")
    command = f'bash "$CLAUDE_PROJECT_DIR/{HOOK}"'
    starts = settings.setdefault("hooks", {}).setdefault("SessionStart", [])
    if not any(h.get("command") == command for group in starts for h in group.get("hooks", [])):
        starts.append({"hooks": [{"type": "command", "command": command, "timeout": 600}]})
    for key, old in before.items():
        if enabled[key] != old:
            print(f"Đổi {key}: {old} -> {enabled[key]}")
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    hook.parent.mkdir(exist_ok=True)
    hook.write_bytes(source_hook)
    hook.chmod(0o755)
    print(f"Đã ghi {target}. Xem lại rồi commit thư mục .claude/.")


if __name__ == "__main__":
    main()
