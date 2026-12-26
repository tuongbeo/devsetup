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
