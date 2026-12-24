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
for _ in range(2):
    assert run("python3", str(KIT / "install.py"), "--user").returncode == 0
    assert run("python3", str(KIT / "install.py"), str(project), "--cloud").returncode == 0
assert (home / ".claude" / "CLAUDE.md").read_text() == "- ghi chú riêng\n"
for claude_dir, extra in [(home / ".claude", {}), (project / ".claude", {"CLAUDE_PROJECT_DIR": str(project)})]:
    assert "__GATE__" not in (claude_dir / "rules" / "dev-kit.md").read_text()
    assert "deny" in hook(claude_dir, "git push", **extra).stdout
assert not (project / ".claude" / "skills").exists()
assert "dev-flow" not in (project / ".claude" / "rules" / "dev-kit.md").read_text()
assert "CLAUDE_PROJECT_DIR" not in (project / ".claude" / "rules" / "dev-kit.md").read_text()
(project / ".claude" / "hooks" / "review-gate.py").unlink()
r = hook(project / ".claude", "ls", CLAUDE_PROJECT_DIR=str(project))
assert r.returncode == 0, r.stderr
assert run("python3", str(KIT / "install.py"), str(project), "--user").returncode != 0
print("install: đúng")
