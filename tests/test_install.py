#!/usr/bin/env python3
"""Chạy: python3 tests/test_install.py"""
import json
import os
import pathlib
import subprocess
import tempfile

KIT = pathlib.Path(__file__).resolve().parents[1]
tmp = pathlib.Path(tempfile.mkdtemp())
home, project = tmp / "home", tmp / "project"
(home / ".claude").mkdir(parents=True)
(home / ".claude" / "CLAUDE.md").write_text("- ghi chú riêng\n")
project.mkdir()
env = {**os.environ, "HOME": str(home)}


def run(*args, **kw):
    return subprocess.run(args, env=kw.pop("env", env), capture_output=True, text=True, **kw)


def hook(claude_dir, command, **extra):
    settings = json.loads((claude_dir / "settings.json").read_text())
    assert len(settings["hooks"]["PreToolUse"]) == 1
    cmd = settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    return run("bash", "-c", cmd, input=json.dumps({"tool_input": {"command": command}, "cwd": str(project)}),
               env={**env, **extra})


run("git", "init", "-q", str(project), check=True)
(project / ".claude").mkdir()
(project / ".claude" / "settings.json").write_text('{"permissions": {"allow": ["X"]}}')
(project / ".claude" / "rules").mkdir(parents=True)
(project / ".claude" / "rules" / "dev-kit.md").write_text("cũ\n")
for _ in range(2):
    assert run("python3", str(KIT / "install.py"), "--user").returncode == 0
    assert run("python3", str(KIT / "install.py"), str(project), "--cloud").returncode == 0
assert (home / ".claude" / "CLAUDE.md").read_text() == "- ghi chú riêng\n"
for claude_dir, extra in [(home / ".claude", {}), (project / ".claude", {"CLAUDE_PROJECT_DIR": str(project)})]:
    assert "__GATE__" not in (claude_dir / "rules" / "devsetup.md").read_text()
    assert "deny" in hook(claude_dir, "git push", **extra).stdout
assert json.loads((project / ".claude" / "settings.json").read_text())["permissions"] == {"allow": ["X"]}
# repo bản --cloud chạy chế độ mặc định sẽ nạp rules và cổng chặn hai lần
r = run("python3", str(KIT / "install.py"), str(project), "--repo", "o/r")
assert r.returncode != 0 and "--cloud" in r.stderr, r.stderr
assert not (project / ".claude" / "skills").exists()
assert "dev-flow" not in (project / ".claude" / "rules" / "devsetup.md").read_text()
assert "CLAUDE_PROJECT_DIR" not in (project / ".claude" / "rules" / "devsetup.md").read_text()
(project / ".claude" / "hooks" / "review-gate.py").unlink()
r = hook(project / ".claude", "ls", CLAUDE_PROJECT_DIR=str(project))
assert r.returncode == 0, r.stderr
assert run("python3", str(KIT / "install.py"), str(project), "--user").returncode != 0
assert not (project / ".claude" / "rules" / "dev-kit.md").exists()

# project cài từ thời "dev-kit" được chuyển sang tên mới, giữ lựa chọn tắt plugin
old = tmp / "old"
(old / ".claude").mkdir(parents=True)
(old / ".claude" / "settings.json").write_text(json.dumps({
    "extraKnownMarketplaces": {"dev-kit": {"source": {"source": "github", "repo": "o/r"}}},
    "enabledPlugins": {"kit@dev-kit": True, "playwright@dev-kit": False, "playwright@devsetup": True,
                       "context7@dev-kit": True}}))
for _ in range(2):
    assert run("python3", str(KIT / "install.py"), str(old), "--repo", "o/r").returncode == 0
text = (old / ".claude" / "settings.json").read_text()
assert "dev-kit" not in text, text
new = json.loads(text)
assert list(new["extraKnownMarketplaces"]) == ["devsetup"]
assert new["enabledPlugins"]["devsetup@devsetup"] is True
assert "kit@devsetup" not in new["enabledPlugins"]
assert new["enabledPlugins"]["playwright@devsetup"] is False
assert len(new["hooks"]["SessionStart"]) == 1
assert "context7@devsetup" not in new["enabledPlugins"]
assert new["enabledPlugins"]["superpowers@claude-plugins-official"] is False
copied = old / ".claude" / "hooks" / "session-start.sh"
assert copied.read_bytes() == (KIT / ".claude" / "hooks" / "session-start.sh").read_bytes()
assert os.access(copied, os.X_OK)

# hook khởi động chỉ cài plugin đang bật
stub, log = tmp / "bin", tmp / "claude.log"
stub.mkdir()
(stub / "claude").write_text(f'#!/bin/sh\necho "$@" >> "{log}"\n')
(stub / "claude").chmod(0o755)
r = run("bash", str(copied), env={**env, "PATH": f"{stub}:{env['PATH']}", "CLAUDE_CODE_REMOTE": "true",
                                  "CLAUDE_PROJECT_DIR": str(old)})
calls = log.read_text()
assert "marketplace add o/r" in calls and "install devsetup@devsetup" in calls, calls + r.stdout
assert "playwright@devsetup" not in calls, calls
# repo đã cài tên kit: đổi tên, giữ lựa chọn tắt, không bật alias
ren = tmp / "ren"
(ren / ".claude").mkdir(parents=True)
(ren / ".claude" / "settings.json").write_text(json.dumps({"enabledPlugins": {"kit@devsetup": False}}))
assert run("python3", str(KIT / "install.py"), str(ren), "--repo", "o/r").returncode == 0
on = json.loads((ren / ".claude" / "settings.json").read_text())["enabledPlugins"]
assert on["devsetup@devsetup"] is False and "kit@devsetup" not in on, on
market = json.loads((KIT / ".claude-plugin" / "marketplace.json").read_text())
entries = {e["name"]: e for e in market["plugins"]}
assert entries["kit"]["source"] == entries["devsetup"]["source"] and entries["kit"]["category"] == "alias"
assert json.loads((KIT / "plugins/kit/.claude-plugin/plugin.json").read_text())["name"] == "devsetup"
# profile: mặc định không có plugin ui, --ui thì cộng thêm
def install(target, *args):
    return run("python3", str(KIT / "install.py"), str(target), "--repo", "o/r", *args)


app = tmp / "app"
app.mkdir()
ui = {p["name"] for p in json.loads((KIT / ".claude-plugin" / "marketplace.json").read_text())["plugins"]
      if p.get("category") == "ui"}


def read():
    return json.loads((app / ".claude" / "settings.json").read_text())


assert install(app).returncode == 0
assert not [k for k in read()["enabledPlugins"] if k.split("@")[0] in ui]
assert "DEVSETUP_UI" not in read()["env"]
assert read() == {**json.loads((KIT / ".claude" / "settings.json").read_text()),
                  "extraKnownMarketplaces": read()["extraKnownMarketplaces"]}
assert install(app, "--ui", "ios").returncode == 0
assert install(app, "--ui", "web").returncode == 0
assert all(read()["enabledPlugins"][f"{n}@devsetup"] for n in ui)
assert read()["env"]["DEVSETUP_UI"] == "web,ios"
assert read()["env"]["DO_NOT_TRACK"] == "1"
assert install(app).returncode == 0 and read()["env"]["DEVSETUP_UI"] == "web,ios"
# tắt tay rồi cập nhật thì giữ tắt; gõ --ui thì bật lại; cập nhật không --ui vẫn thêm plugin ui mới
s = read()
s["enabledPlugins"]["emil@devsetup"] = False
del s["enabledPlugins"]["ux-writing@devsetup"], s["enabledPlugins"]["impeccable@impeccable"]
(app / ".claude" / "settings.json").write_text(json.dumps(s))
assert install(app).returncode == 0
assert read()["enabledPlugins"]["emil@devsetup"] is False
assert read()["enabledPlugins"]["ux-writing@devsetup"] is True
assert read()["enabledPlugins"]["impeccable@impeccable"] is False
assert install(app, "--ui", "web").returncode == 0 and read()["enabledPlugins"]["emil@devsetup"] is True
assert "## Giao diện" not in (project / ".claude" / "rules" / "devsetup.md").read_text()
assert "## An toàn" in (project / ".claude" / "rules" / "devsetup.md").read_text()
for bad in (["--ui", "macos"], ["--ui", ""], ["--ui", "web", "--cloud"]):
    assert run("python3", str(KIT / "install.py"), str(app), *bad).returncode != 0, bad

# hook của kit-ui chỉ in rules của platform đã khai
kit_ui = KIT / "plugins" / "kit-ui"
start = json.loads((kit_ui / "hooks" / "hooks.json").read_text())["hooks"]["SessionStart"][0]["hooks"][0]["command"]
r = run("bash", "-c", start, env={**env, "CLAUDE_PLUGIN_ROOT": str(kit_ui), "DEVSETUP_UI": "web,android"})
assert r.returncode == 0, r.stderr
assert "Quy trình giao diện" in r.stdout and "## Web" in r.stdout and "## Android" in r.stdout
assert "## iOS" not in r.stdout
print("install: đúng")
