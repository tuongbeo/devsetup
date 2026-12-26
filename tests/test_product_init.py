#!/usr/bin/env python3
"""Chạy: python3 tests/test_product_init.py"""
import pathlib

KIT = pathlib.Path(__file__).resolve().parents[1]


def read(path):
    return (KIT / path).read_text(encoding="utf-8")


skill = read("plugins/kit/skills/product-init/SKILL.md")
questions = read("plugins/kit/skills/product-init/questions.md")
assert skill.startswith("---\nname: product-init\n")
assert "disable-model-invocation: true" in skill.split("---")[1]
for text in ("PRODUCT.md", "docs/roadmap.md", "docs/checklist.md", "docs/architecture.md",
             "docs/decisions.md", ".claude/rules/project.md", ".claude/product-init-answers.md",
             "questions.md", "AskUserQuestion", "<!-- impeccable:product-schema 1 -->",
             "[PO]", "[Đề xuất]", "[Giả định]", "[Còn thiếu]", "[ ]", "[~]", "[x]", "[!]", "secret"):
    assert text in skill, text
assert "Success Metrics" not in skill
for text in ("Chưa biết, đề xuất giúp", "Website, landing page", "Web app, admin", "Mobile",
             "API, backend", "CLI, library", "AI agent, MCP", "key"):
    assert text in questions, text

build = read("plugins/kit/skills/build/SKILL.md")
assert build.startswith("---\nname: build\n")
assert "disable-model-invocation: true" in build.split("---")[1]
for text in ("docs/roadmap.md", "docs/checklist.md", "docs/decisions.md", "git log", "mvp-",
             "[~]", "[!]", "/devsetup:product-init", "brainstorming", "review-gate.py"):
    assert text in build, text

rules = read("plugins/kit/rules.md")
assert "/devsetup:build" in rules and "docs/checklist.md" in rules
assert "/devsetup:build" in read("plugins/kit-ui/rules-ui.md")

install = read("docs/install.md")
assert "$d/devsetup/plugins/kit/skills/product-init/SKILL.md" in install
assert "Sản phẩm tôi muốn làm:" in install
usage = read("docs/usage.md")
assert "/devsetup:product-init" in usage and "/devsetup:build" in usage

# phiên mới giữa MVP không làm lại mục đã xong, MVP còn [!] không kẹt, push bị giới hạn nhánh vẫn làm được
for text in ("git fetch", "đã được merge", "trả về `[ ]`", "nhánh chỉ định", "secret", "localhost"):
    assert text in " ".join(build.split()), text
assert "localhost" in rules and "secret" in rules

for text in ("--no-merged", "Không bắt đầu MVP kế", "trạng thái PR"):
    assert text in " ".join(build.split()), text
maintenance = read("docs/maintenance.md")
assert "claude plugin install devsetup@devsetup" in maintenance and "test_product_init.py" in maintenance
