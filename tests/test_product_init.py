#!/usr/bin/env python3
"""Chạy: python3 tests/test_product_init.py"""
import json
import os
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


skill = read("plugins/devsetup/skills/product-init/SKILL.md")
questions = read("plugins/devsetup/skills/product-init/questions.md")
assert skill.startswith("---\nname: product-init\n")
assert "disable-model-invocation: true" in skill.split("---")[1]
for text in ("PRODUCT.md", "docs/roadmap.md", "docs/checklist.md", "docs/architecture.md",
             "docs/decisions.md", ".claude/rules/project.md", ".claude/product-init-answers.md",
             "questions.md", "AskUserQuestion", "<!-- impeccable:product-schema 1 -->",
             "[PO]", "[Đề xuất]", "[Giả định]", "[Còn thiếu]", "[ ]", "[~]", "[x]", "[!]", "secret"):
    assert text in skill, text
assert "Success Metrics" not in skill
# subagent: đọc code, review độc lập, có fallback; review xong mới xoá file câu trả lời
sub = skill.split("## Subagent")[1].split("\n## ")[0]
for text in ("`sonnet`", "`opus`", "không thêm tính năng", "không sửa file", "Review một lần", "không dùng được"):
    assert text in " ".join(sub.split()), text
flat_skill = " ".join(skill.split())
assert flat_skill.index("subagent review") < flat_skill.index("xoá `.claude/product-init-answers.md`")
for text in ("Chưa biết, đề xuất giúp", "Website, landing page", "Web app, admin", "Mobile",
             "API, backend", "CLI, library", "AI agent, MCP", "key"):
    assert text in questions, text

build = read("plugins/devsetup/skills/build/SKILL.md")
assert build.startswith("---\nname: build\n")
assert "disable-model-invocation: true" in build.split("---")[1]
for text in ("docs/roadmap.md", "docs/checklist.md", "docs/decisions.md", "git log", "mvp-",
             "[~]", "[!]", "/devsetup:product-init", "brainstorming", "review-gate.py"):
    assert text in build, text

rules = read("plugins/devsetup/rules.md")
assert "/devsetup:build" in rules and "docs/checklist.md" in rules
assert "/devsetup:build" in read("plugins/devsetup-ui/rules-ui.md")

install = read("docs/install.md")
assert "$d/devsetup/plugins/devsetup/skills/product-init/SKILL.md" in install
# prompt người dùng dán không có chỗ phải điền tay
for doc in ("README.md", "docs/install.md"):
    for block in read(doc).split("```text\n")[1:]:
        assert not re.search(r"<[^<>\n]+>", block.split("```")[0]), doc
usage = read("docs/usage.md")
assert "/devsetup:product-init" in usage and "/devsetup:build" in usage

# phiên mới giữa MVP không làm lại mục đã xong, MVP còn [!] không kẹt, push bị giới hạn nhánh vẫn làm được
for text in ("git fetch", "đã được merge", "trả về `[ ]`", "nhánh chỉ định", "secret", "localhost"):
    assert text in " ".join(build.split()), text
assert "localhost" in rules and "secret" in rules

for text in ("--no-merged", "Không bắt đầu MVP kế", "trạng thái PR"):
    assert text in " ".join(build.split()), text
maintenance = read("docs/maintenance.md")
assert "test_product_init.py" in maintenance


# luồng SDD: hai chế độ, chọn MVP, nghiệm thu, develop, điểm dừng khung giao diện
flat = " ".join(build.split())
for text in ("$ARGUMENTS", "`all`", "superpowers:brainstorming", "superpowers:writing-plans",
             "superpowers:subagent-driven-development", "develop", "CI", "Nghiệm thu", "M0",
             "Không gọi superpowers:finishing-a-development-branch", "phụ thuộc"):
    assert text in flat, text
assert "prototype" not in flat
for text in ("M0 Khung giao diện", ".xcodeproj", "Gradle", "Nghiệm thu:"):
    assert text in skill, text

release = read("plugins/devsetup/skills/release/SKILL.md")
assert release.startswith("---\nname: release\n")
assert "disable-model-invocation: true" in release.split("---")[1]
for text in ("develop", "rollback", "đồng ý", "docs/architecture.md", "review-gate.py"):
    assert text in release, text
assert "/devsetup:release" in rules and "develop" in rules and "/devsetup:release" in usage
assert "Không chờ tôi duyệt screenshot khung" not in read("plugins/devsetup-ui/rules-ui.md")

for text in ("PR của MVP trước còn mở", "Nghiệm thu ở cuối", "commit và push trước mỗi lần dừng", "`[~]`, đường dẫn spec",
             "cả `push` vào `develop`", "merge commit", "so với `origin/develop`", "không giữ chân",
             "thiếu dòng này coi là `chưa`", "của MVP khác"):
    assert text in flat, text
assert "Hotfix" in rules.split("## Release")[1].split("##")[0]
assert "origin/develop" in skill
assert "gh release create" in release
assert "localhost" in read("plugins/devsetup/rules-subagent.md")

assert "vào `develop` bằng PR riêng" in flat

# subagent nhận rules rút gọn qua additionalContext
def subagent_context(plugin, **env):
    root = ROOT / "plugins" / plugin
    hooks = json.loads((root / "hooks" / "hooks.json").read_text())["hooks"]["SubagentStart"]
    out = subprocess.run(["bash", "-c", hooks[0]["hooks"][0]["command"]], capture_output=True, text=True,
                         check=True, env={**os.environ, "CLAUDE_PLUGIN_ROOT": str(root), **env}).stdout
    if not out:
        return ""
    spec = json.loads(out)["hookSpecificOutput"]
    assert spec["hookEventName"] == "SubagentStart"
    return spec["additionalContext"]


core = subagent_context("devsetup")
for text in ("TDD", "không push", "deploy"):
    assert text in core, text
web = subagent_context("devsetup-ui", DEVSETUP_UI="web")
assert "shadcn" in web and "SwiftUI" not in web
assert subagent_context("devsetup-ui", DEVSETUP_UI="") == ""
