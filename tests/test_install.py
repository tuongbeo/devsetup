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
assert new["enabledPlugins"]["kit@devsetup"] is True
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
assert "marketplace add o/r" in calls and "install kit@devsetup" in calls, calls + r.stdout
assert "playwright@devsetup" not in calls, calls
print("install: đúng")
