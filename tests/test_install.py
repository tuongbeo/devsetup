#!/usr/bin/env python3
"""Chạy: python3 tests/test_install.py"""
import json
import os
import pathlib
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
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
for _ in range(2):
    assert run("python3", str(ROOT / "install.py"), "--user").returncode == 0
    assert run("python3", str(ROOT / "install.py"), str(project), "--cloud").returncode == 0
assert (home / ".claude" / "CLAUDE.md").read_text() == "- ghi chú riêng\n"
for claude_dir, extra in [(home / ".claude", {}), (project / ".claude", {"CLAUDE_PROJECT_DIR": str(project)})]:
    assert "__GATE__" not in (claude_dir / "rules" / "devsetup.md").read_text()
    assert "deny" in hook(claude_dir, "git push", **extra).stdout
assert json.loads((project / ".claude" / "settings.json").read_text())["permissions"] == {"allow": ["X"]}
# repo bản --cloud chạy chế độ mặc định sẽ nạp rules và cổng chặn hai lần
r = run("python3", str(ROOT / "install.py"), str(project), "--repo", "o/r")
assert r.returncode != 0 and "--cloud" in r.stderr, r.stderr
assert not (project / ".claude" / "skills").exists()
assert "dev-flow" not in (project / ".claude" / "rules" / "devsetup.md").read_text()
assert "CLAUDE_PROJECT_DIR" not in (project / ".claude" / "rules" / "devsetup.md").read_text()
(project / ".claude" / "hooks" / "review-gate.py").unlink()
r = hook(project / ".claude", "ls", CLAUDE_PROJECT_DIR=str(project))
assert r.returncode == 0, r.stderr
assert run("python3", str(ROOT / "install.py"), str(project), "--user").returncode != 0

# cài lại giữ lựa chọn tắt plugin
old = tmp / "old"
(old / ".claude").mkdir(parents=True)
(old / ".claude" / "settings.json").write_text(json.dumps({"enabledPlugins": {"playwright@devsetup": False}}))
for _ in range(2):
    assert run("python3", str(ROOT / "install.py"), str(old), "--repo", "o/r").returncode == 0
new = json.loads((old / ".claude" / "settings.json").read_text())
assert new["enabledPlugins"]["devsetup@devsetup"] is True
assert new["enabledPlugins"]["playwright@devsetup"] is False
assert len(new["hooks"]["SessionStart"]) == 1
assert new["enabledPlugins"]["superpowers@claude-plugins-official"] is False
copied = old / ".claude" / "hooks" / "session-start.sh"
assert copied.read_bytes() == (ROOT / ".claude" / "hooks" / "session-start.sh").read_bytes()
assert os.access(copied, os.X_OK)

# hook khởi động có sẵn khác nội dung: dừng trước khi ghi bất cứ file nào
own = tmp / "own"
(own / ".claude" / "hooks").mkdir(parents=True)
(own / ".claude" / "settings.json").write_text("{}")
(own / ".claude" / "hooks" / "session-start.sh").write_text("echo riêng\n")
r = run("python3", str(ROOT / "install.py"), str(own), "--repo", "o/r")
assert r.returncode != 0 and "session-start.sh" in r.stderr, r.stderr
assert (own / ".claude" / "settings.json").read_text() == "{}"
assert (own / ".claude" / "hooks" / "session-start.sh").read_text() == "echo riêng\n"

# hook do devsetup từng phát hành thì nâng cấp được; đổi session-start.sh mà quên thêm hash cũ sẽ fail ở đây
hook_path = ".claude/hooks/session-start.sh"
for rev in run("git", "-C", str(ROOT), "log", "--format=%H", "--", hook_path, check=True).stdout.split():
    shipped = run("git", "-C", str(ROOT), "show", f"{rev}:{hook_path}")
    if shipped.returncode:
        continue
    (own / hook_path).write_text(shipped.stdout)
    r = run("python3", str(ROOT / "install.py"), str(own), "--repo", "o/r")
    assert r.returncode == 0, (rev, r.stderr)
    assert (own / hook_path).read_bytes() == (ROOT / hook_path).read_bytes()

# mỗi plugin của repo nằm đúng thư mục trùng tên, không còn tên cũ
for e in json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())["plugins"]:
    if isinstance(e["source"], str):
        assert e["source"] == f"./plugins/{e['name']}" and e["name"].startswith("devsetup"), e
        assert json.loads((ROOT / e["source"] / ".claude-plugin" / "plugin.json").read_text())["name"] == e["name"]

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
# marketplace đã có sẵn trên máy phải được làm mới, plugin đã cài phải được nâng version
assert calls.index("marketplace update devsetup") < calls.index("install devsetup@devsetup"), calls
assert "plugin update devsetup@devsetup --scope user" in calls, calls
# marketplace kiểu khác (git, url, npm) không làm hook dừng
s = json.loads((old / ".claude" / "settings.json").read_text())
s["extraKnownMarketplaces"]["khac"] = {"source": {"source": "git", "url": "https://example.com/x.git"}}
(old / ".claude" / "settings.json").write_text(json.dumps(s))
log.unlink()
r = run("bash", str(copied), env={**env, "PATH": f"{stub}:{env['PATH']}", "CLAUDE_CODE_REMOTE": "true",
                                  "CLAUDE_PROJECT_DIR": str(old)})
assert "install devsetup@devsetup" in log.read_text(), r.stdout
# `marketplace add` đổi tên plugin cũ ngay trong settings.json: hook phải đọc lại danh sách sau đó
(old / ".claude" / "settings.json").write_text(json.dumps({
    "extraKnownMarketplaces": {"devsetup": {"source": {"source": "directory", "path": "/d"}}},
    "enabledPlugins": {"kit@devsetup": True}}))
(stub / "claude").write_text(f'''#!/bin/sh
echo "$@" >> "{log}"
case "$*" in
  "plugin marketplace add"*) sed -i.bak s/kit@devsetup/devsetup@devsetup/ .claude/settings.json ;;
esac
case " $FAIL " in *" $2 "*|*" $2-$3 "*) exit 1 ;; esac
''')


def start_hook(fail=""):
    log.unlink()
    r = run("bash", str(copied), env={**env, "PATH": f"{stub}:{env['PATH']}", "CLAUDE_CODE_REMOTE": "true",
                                      "CLAUDE_PROJECT_DIR": str(old), "FAIL": fail})
    return json.loads(r.stdout)["systemMessage"], log.read_text()


msg, calls = start_hook()
assert "marketplace add /d" in calls and "install devsetup@devsetup" in calls, calls
assert "kit@devsetup" not in calls and msg == "devsetup: đã cài đủ plugin", (calls, msg)
# lỗi cài, lỗi làm mới marketplace và lỗi update đều phải hiện ra
msg, _ = start_hook("install marketplace-update")
assert "cài lỗi devsetup@devsetup" in msg and "Chưa cập nhật được devsetup." in msg, msg
msg, _ = start_hook("update")
assert "cài lỗi" not in msg and "Chưa cập nhật được devsetup@devsetup." in msg, msg
assert "đã cài đủ" not in msg, msg
# tên plugin cũ được Claude Code tự chuyển sang tên mới
assert json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())["renames"] == {
    "kit": "devsetup", "kit-ui": "devsetup-ui"}


# project cài từ thời tên cũ: chạy lại installer thì chuyển tên, giữ trạng thái tắt
renamed = tmp / "renamed"
(renamed / ".claude").mkdir(parents=True)
(renamed / ".claude" / "settings.json").write_text(json.dumps(
    {"enabledPlugins": {"kit@devsetup": False, "kit-ui@devsetup": True}}))
r = run("python3", str(ROOT / "install.py"), str(renamed), "--repo", "o/r", "--ui", "web")
assert r.returncode == 0, r.stderr
keys = json.loads((renamed / ".claude" / "settings.json").read_text())["enabledPlugins"]
assert not [k for k in keys if k.startswith("kit")], keys
assert keys["devsetup@devsetup"] is False and keys["devsetup-ui@devsetup"] is True, keys
assert "Đổi tên kit@devsetup -> devsetup@devsetup" in r.stdout, r.stdout
# có cả hai tên thì lựa chọn theo tên mới được giữ
(renamed / ".claude" / "settings.json").write_text(json.dumps(
    {"enabledPlugins": {"kit@devsetup": True, "devsetup@devsetup": False}}))
assert run("python3", str(ROOT / "install.py"), str(renamed), "--repo", "o/r").returncode == 0
keys = json.loads((renamed / ".claude" / "settings.json").read_text())["enabledPlugins"]
assert keys["devsetup@devsetup"] is False and "kit@devsetup" not in keys, keys
# console không phải UTF-8 không làm installer chết
(renamed / ".claude" / "settings.json").write_text(json.dumps({"enabledPlugins": {"kit@devsetup": True}}))
r = run("python3", str(ROOT / "install.py"), str(renamed), "--repo", "o/r",
        env={**env, "PYTHONIOENCODING": "cp1252"}, encoding="utf-8")
assert r.returncode == 0, r.stderr


# profile: mặc định không có plugin ui, --ui thì cộng thêm
def install(target, *args):
    return run("python3", str(ROOT / "install.py"), str(target), "--repo", "o/r", *args)


app = tmp / "app"
app.mkdir()
ui = {p["name"] for p in json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())["plugins"]
      if p.get("category") == "ui"}


def read():
    return json.loads((app / ".claude" / "settings.json").read_text())


assert install(app).returncode == 0
assert not [k for k in read()["enabledPlugins"] if k.split("@")[0] in ui]
assert "DEVSETUP_UI" not in read()["env"]
assert read() == {**json.loads((ROOT / ".claude" / "settings.json").read_text()),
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
assert "## Release" not in (project / ".claude" / "rules" / "devsetup.md").read_text()
# bản chép thẳng không có skill build và quy trình giao diện
for claude_dir in (home / ".claude", project / ".claude"):
    text = (claude_dir / "rules" / "devsetup.md").read_text()
    assert "/devsetup:build" not in text and "Quy trình giao diện" not in text, claude_dir
for bad in (["--ui", "macos"], ["--ui", ""], ["--ui", "web", "--cloud"]):
    assert run("python3", str(ROOT / "install.py"), str(app), *bad).returncode != 0, bad

# hook của devsetup-ui chỉ in rules của platform đã khai
ui_dir = ROOT / "plugins" / "devsetup-ui"
start = json.loads((ui_dir / "hooks" / "hooks.json").read_text())["hooks"]["SessionStart"][0]["hooks"][0]["command"]
r = run("bash", "-c", start, env={**env, "CLAUDE_PLUGIN_ROOT": str(ui_dir), "DEVSETUP_UI": "web,android"})
assert r.returncode == 0, r.stderr
assert "Quy trình giao diện" in r.stdout and "## Web" in r.stdout and "## Android" in r.stdout
assert "## iOS" not in r.stdout
print("install: đúng")
