# Hồ sơ sản phẩm và tự phát triển theo roadmap: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** PO duyệt hồ sơ một lần, agent tự phát triển từng MVP và bàn giao.

**Architecture:** Hai skill markdown trong plugin `devsetup` (tên mới của `kit`, thư mục vẫn là `plugins/kit`) và phần ngoại lệ trong rules. `install.py` chỉ đổi phần chuyển tên.

**Tech Stack:** Markdown, Python 3 stdlib (test).

**Spec:** `docs/superpowers/specs/2026-12-26-product-init-design.md`

## Global Constraints
- Tiếng Việt, giữ thuật ngữ; câu hỏi cho PO không dùng thuật ngữ chưa giải thích.
- File sinh ra: `PRODUCT.md`, `docs/roadmap.md`, `docs/checklist.md`, `docs/architecture.md`, `docs/decisions.md`, `.claude/rules/project.md`.
- Không có Success Metrics, Riskiest Assumptions.
- Trạng thái roadmap: `[ ]`, `[~]`, `[x]`, `[!]`.
- Không tự deploy, restart, migrate, xoá dữ liệu, merge. Không sửa `review-gate.py`.
- Không chép nội dung từ Product-Manager-Skills. Không thêm dependency.

## Review Focus
- Repo đã có file hồ sơ: giữ nội dung cũ, hỏi trước khi bổ sung.
- PO dán key vào chat: không ghi vào file, hướng dẫn đặt vào secret.
- Session mới giữa MVP: tiếp mục `[~]`, không làm lại mục `[x]`.
- Mọi mục còn lại đều `[!]`: bàn giao phần đã xong, nêu lý do chặn, không lặp vô hạn.
- `/devsetup:build` khi chưa có `docs/roadmap.md`: dừng, đề nghị chạy `/devsetup:product-init`.

---

### Task 1: Đổi tên plugin `kit` thành `devsetup`

**Files:**
- Modify: `.claude-plugin/marketplace.json`, `plugins/kit/.claude-plugin/plugin.json`, `install.py`, `.claude/settings.json`, `.claude/hooks/session-start.sh` (thông báo lỗi), `README.md`, `docs/install.md`, `docs/maintenance.md`
- Test: `tests/test_install.py`

**Interfaces:**
- Produces: plugin `devsetup@devsetup`, prefix skill `devsetup:`; entry alias `kit` có `"category": "alias"`, cùng `source`.

- [ ] **Step 1: Sửa test cho tên mới** (thay assert `kit@devsetup is True` và `install kit@devsetup`)

```python
assert new["enabledPlugins"]["devsetup@devsetup"] is True
assert "kit@devsetup" not in new["enabledPlugins"]
assert "install devsetup@devsetup" in calls

# repo đã cài tên kit: đổi tên, giữ lựa chọn tắt, không bật alias
ren = tmp / "ren"
(ren / ".claude").mkdir(parents=True)
(ren / ".claude" / "settings.json").write_text(json.dumps({"enabledPlugins": {"kit@devsetup": False}}))
assert run("python3", str(KIT / "install.py"), str(ren), "--repo", "o/r").returncode == 0
on = json.loads((ren / ".claude" / "settings.json").read_text())["enabledPlugins"]
assert on["devsetup@devsetup"] is False and "kit@devsetup" not in on

market = json.loads((KIT / ".claude-plugin" / "marketplace.json").read_text())
entries = {e["name"]: e for e in market["plugins"]}
assert entries["kit"]["source"] == entries["devsetup"]["source"] and entries["kit"]["category"] == "alias"
assert json.loads((KIT / "plugins/kit/.claude-plugin/plugin.json").read_text())["name"] == "devsetup"
```

- [ ] **Step 2:** `python3 tests/test_install.py` → FAIL.
- [ ] **Step 3:** Đổi `name` và đặt `version` `2.0.0` trong `plugin.json`; thêm hai entry vào marketplace. `install.py`: map `{"kit": "devsetup"}` áp cho khoá `@dev-kit` và `@devsetup`, gộp theo cách hiện có (tắt ở một bên thì giữ tắt), bỏ qua entry `category == "alias"`. Sửa `.claude/settings.json` và tài liệu.
- [ ] **Step 4:** `docs/maintenance.md`: repo đã cài chạy lại `install.py`; alias sẽ gỡ sau khi mọi repo đã chuyển.
- [ ] **Step 5:** Test → PASS. Với `HOME` và `CLAUDE_CONFIG_DIR` riêng: `claude plugin marketplace add <đường dẫn repo>`, rồi `claude plugin install kit@devsetup` → thành công.
- [ ] **Step 6:** Commit `feat!: đổi plugin kit thành devsetup, giữ alias kit`.

### Task 2: Skill `product-init`

**Files:**
- Create: `plugins/kit/skills/product-init/SKILL.md`, `plugins/kit/skills/product-init/questions.md`, `tests/test_product_init.py`
- Modify: `plugins/kit/.claude-plugin/plugin.json`, `.github/workflows/test.yml`

**Interfaces:**
- Produces: sáu file trong Global Constraints, đúng định dạng spec; file tạm `.claude/product-init-answers.md`.

- [ ] **Step 1: Viết test fail**

```python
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
```

- [ ] **Step 2:** Chạy → FAIL `FileNotFoundError`.
- [ ] **Step 3:** Viết `SKILL.md` (frontmatter `name`, `description`, `disable-model-invocation: true`) theo các mục "Người dùng", "Bộ file", "Khởi tạo" của spec; checklist mặc định chép nguyên. Heading `PRODUCT.md`: schema `impeccable` (`Platform`, `Stack`, `Users`, `Product Purpose`, `Positioning`, `Operating Context`, `Capabilities and Constraints`, `Brand Commitments`, `Evidence on Hand`, `Product Principles`, `Accessibility & Inclusion`) thêm `Goals`, `Non-goals`, `Value Proposition`; `Platform` chỉ nhận `web`, `ios`, `android`, `adaptive`, không có giao diện thì bỏ. `project.md` chứa mục lục và câu: thay đổi chạm tới hồ sơ thì sửa hồ sơ trong cùng PR. File tạm được xoá sau khi sinh xong, không commit.
- [ ] **Step 4:** Viết `questions.md` từ mục "Câu hỏi" của spec.
- [ ] **Step 5:** Thêm test vào workflow. Test → PASS.
- [ ] **Step 6:** Commit `feat: thêm skill product-init`.

### Task 3: Skill `build`

**Files:**
- Create: `plugins/kit/skills/build/SKILL.md`
- Test: `tests/test_product_init.py`

**Interfaces:**
- Consumes: sáu file của Task 2.
- Produces: lệnh `/devsetup:build`; tên chế độ "đang chạy `/devsetup:build`".

- [ ] **Step 1: Thêm test**

```python
build = read("plugins/kit/skills/build/SKILL.md")
assert build.startswith("---\nname: build\n")
assert "disable-model-invocation: true" in build.split("---")[1]
for text in ("docs/roadmap.md", "docs/checklist.md", "docs/decisions.md", "git log", "mvp-",
             "[~]", "[!]", "/devsetup:product-init", "brainstorming", "review-gate.py"):
    assert text in build, text
```

- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3:** Viết skill theo mục "Tự phát triển" và "Ngoại lệ rule" của spec, gồm hai trường hợp trong Review Focus (chưa có roadmap; mọi mục bị chặn).
- [ ] **Step 4:** Test → PASS.
- [ ] **Step 5:** Commit `feat: thêm skill build`.

### Task 4: Ngoại lệ trong rules

**Files:**
- Modify: `plugins/kit/rules.md`, `plugins/kit-ui/rules-ui.md`, `plugins/kit-ui/.claude-plugin/plugin.json` (tăng minor)
- Test: `tests/test_product_init.py`

- [ ] **Step 1: Thêm test**

```python
rules = read("plugins/kit/rules.md")
assert "/devsetup:build" in rules and "docs/checklist.md" in rules
assert "/devsetup:build" in read("plugins/kit-ui/rules-ui.md")
```

- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3:** `rules.md`: thêm mục ngoại lệ đúng như spec, chỉ áp dụng khi người dùng tự gõ `/devsetup:build`; bước 3 của review đối chiếu diff với tiêu chí roadmap và `docs/checklist.md` nếu có. `rules-ui.md`: thêm một câu cho phép bỏ qua hai điểm chờ duyệt (screenshot, component tự viết) trong chế độ này.
- [ ] **Step 4:** Cả ba file test → PASS.
- [ ] **Step 5:** Commit `feat: cho phép agent tự chủ khi chạy /devsetup:build`.

### Task 5: Prompt cài và tài liệu

**Files:**
- Modify: `docs/install.md`, `README.md`, `docs/usage.md`
- Test: `tests/test_product_init.py`

- [ ] **Step 1: Thêm test**

```python
install = read("docs/install.md")
assert "$d/devsetup/plugins/kit/skills/product-init/SKILL.md" in install
assert "Sản phẩm tôi muốn làm:" in install
usage = read("docs/usage.md")
assert "/devsetup:product-init" in usage and "/devsetup:build" in usage
```

- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3:** Prompt: thêm dòng `Sản phẩm tôi muốn làm: <mô tả>` (trống thì agent hỏi) và cho phép dừng để hỏi; bỏ câu hỏi giao diện ở bước 1; sau bước tạo nhánh thì clone và làm theo `SKILL.md`; installer thêm `--ui` theo platform đã chọn; commit thêm đúng sáu file; bước cuối hướng dẫn PO merge, mở session mới, gõ `/devsetup:build`, rồi dừng.
- [ ] **Step 4:** `README.md` và `docs/usage.md`: hai lệnh, chỉ Cách A, vòng bàn giao theo MVP.
- [ ] **Step 5:** Cả ba file test → PASS.
- [ ] **Step 6:** Commit `docs: prompt cài hỏi PO và hướng dẫn /devsetup:build`.

### Task 6: Chạy thử

- [ ] **Step 1:** Trong scratchpad, repo trống và repo đã có `PRODUCT.md`: subagent làm theo `product-init`, đóng vai PO với "ứng dụng quản lý chi tiêu". Kiểm sáu file, nội dung cũ còn nguyên.
- [ ] **Step 2:** Với roadmap hai mục nhỏ (một mục cần key không có), subagent làm theo `build` trên remote giả (bare repo). Kiểm: mục một `[x]` và đã push, mục hai `[!]`, `decisions.md` có ghi, không hỏi thêm câu nào.
- [ ] **Step 3:** Sửa skill nếu lệch, commit. Ghi rõ chưa thử được: `AskUserQuestion`, tạo PR thật, prompt cài đầu-cuối trên cloud.
