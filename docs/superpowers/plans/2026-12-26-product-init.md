# Khởi tạo hồ sơ sản phẩm: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** PO mô tả sản phẩm, agent hỏi, sinh ba file hồ sơ, cài plugin devsetup rồi dừng.

**Architecture:** Quy trình là một skill markdown trong plugin `kit`; prompt cài đọc skill từ bản clone. `install.py` không đổi.

**Tech Stack:** Markdown, Python 3 stdlib (test).

**Spec:** `docs/superpowers/specs/2026-12-26-product-init-design.md`

## Global Constraints
- Tài liệu và câu hỏi bằng tiếng Việt, giữ thuật ngữ; câu hỏi không dùng thuật ngữ kỹ thuật chưa giải thích.
- File sinh ra đúng ba: `PRODUCT.md`, `docs/architecture.md`, `.claude/rules/project.md`. Không có `requirements.md`, `goal.md`, `DESIGN.md`.
- Trọng tâm là sản phẩm (vấn đề, giá trị, metric, giả định, roadmap); kỹ thuật do agent đề xuất.
- Mỗi mục trong hồ sơ ghi nguồn: `[PO]`, `[Đề xuất]`, `[Giả định]`, `[Còn thiếu]`.
- Không chép nội dung từ Product-Manager-Skills (CC BY-NC-SA 4.0).
- Mỗi vòng tối đa 3 câu; luôn có "Other" và "Chưa biết, đề xuất giúp".
- File đã có thì không ghi đè, chỉ bổ sung sau khi hỏi.
- Không dựng khung code, không cài công cụ ngoài plugin của devsetup.
- Không thêm dependency.

## Review Focus
- Repo đã có `PRODUCT.md` hoặc `project.md`: giữ nguyên nội dung cũ, hỏi trước khi bổ sung.
- PO trả lời "Chưa biết" cho hầu hết câu: agent đề xuất và ghi rõ là đề xuất, không ghi như PO đã chọn.
- PO không mô tả sản phẩm trong prompt: agent hỏi mô tả trước, không tự bịa.
- Phiên bị ngắt giữa chừng: đọc câu trả lời đã lưu, không hỏi lại.
- Sản phẩm không có giao diện (API, CLI): không truyền `--ui`.

---

### Task 1: Skill `product-init`

**Files:**
- Create: `plugins/kit/skills/product-init/SKILL.md`, `plugins/kit/skills/product-init/questions.md`
- Modify: `plugins/kit/.claude-plugin/plugin.json` (`version` thành `1.4.0`), `.github/workflows/test.yml`
- Test: `tests/test_product_init.py`

**Interfaces:**
- Produces: đường dẫn `plugins/kit/skills/product-init/SKILL.md`; lệnh `/kit:product-init`; file câu trả lời tạm `.claude/product-init-answers.md`.

- [ ] **Step 1: Viết test fail**

```python
#!/usr/bin/env python3
"""Chạy: python3 tests/test_product_init.py"""
import pathlib

KIT = pathlib.Path(__file__).resolve().parents[1]
skill_dir = KIT / "plugins" / "kit" / "skills" / "product-init"
skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
questions = (skill_dir / "questions.md").read_text(encoding="utf-8")

assert skill.startswith("---\nname: product-init\n")
assert "disable-model-invocation: true" in skill.split("---")[1]
for text in ("PRODUCT.md", "docs/architecture.md", ".claude/rules/project.md",
             ".claude/product-init-answers.md", "questions.md", "AskUserQuestion",
             "<!-- impeccable:product-schema 1 -->", "--ui",
             "[PO]", "[Đề xuất]", "[Giả định]", "[Còn thiếu]",
             "Value Proposition", "Success Metrics", "Riskiest Assumptions", "Roadmap"):
    assert text in skill, text
for text in ("Chưa biết, đề xuất giúp", "Website, landing page", "Web app, admin", "Mobile",
             "API, backend", "CLI, library", "AI agent, MCP"):
    assert text in questions, text
```

- [ ] **Step 2:** `python3 tests/test_product_init.py` → FAIL `FileNotFoundError`.

- [ ] **Step 3: Viết `SKILL.md`.** Frontmatter: `name`, `description`, `disable-model-invocation: true`. Nội dung theo mục "Người dùng", "Luồng" (bước 1-6), "File sinh ra" của spec, cộng:
  - Heading của `PRODUCT.md`: `Platform`, `Stack`, `Users`, `Product Purpose`, `Positioning`, `Operating Context`, `Capabilities and Constraints`, `Brand Commitments`, `Evidence on Hand`, `Product Principles`, `Accessibility & Inclusion` (schema của `impeccable`), thêm `Goals`, `Non-goals`, `Value Proposition`, `Success Metrics`, `Riskiest Assumptions`, `Roadmap` (`Now`, `Next`, `Later`). Kèm dòng marker trong test.
  - `Platform` chỉ nhận `web`, `ios`, `android`, `adaptive`; sản phẩm không có giao diện thì bỏ mục này.
  - Lưu câu trả lời vào `.claude/product-init-answers.md` sau mỗi vòng; có sẵn thì đọc trước; xoá sau khi sinh xong ba file; không commit file này.
  - Kết thúc skill bằng việc cho PO xem ba file. Cài đặt, commit, push do prompt cài lo.

- [ ] **Step 4: Viết `questions.md`** từ mục "Bộ câu hỏi" của spec: câu mức độ (prototype, nội bộ, production), 8 câu lõi, bảng module.

- [ ] **Step 5:** Bump version; thêm `- run: python3 tests/test_product_init.py` vào workflow. Chạy test → PASS (không output).

- [ ] **Step 6:** Commit `feat: thêm skill product-init`.

### Task 2: Prompt cài và tài liệu

**Files:**
- Modify: `docs/install.md` (mục "Nhờ AI agent cài"), `README.md`, `docs/usage.md`
- Test: `tests/test_product_init.py`

**Interfaces:**
- Consumes: đường dẫn `SKILL.md` của Task 1.

- [ ] **Step 1: Thêm vào test**

```python
install = (KIT / "docs" / "install.md").read_text(encoding="utf-8")
assert "$d/devsetup/plugins/kit/skills/product-init/SKILL.md" in install
assert "Sản phẩm tôi muốn làm:" in install
assert "/kit:product-init" in (KIT / "docs" / "usage.md").read_text(encoding="utf-8")
```

- [ ] **Step 2:** Chạy test → FAIL `AssertionError`.

- [ ] **Step 3: Sửa prompt.**
  - Đầu prompt thêm dòng `Sản phẩm tôi muốn làm: <mô tả>` (để trống thì agent hỏi). Câu mở đầu cho phép dừng để hỏi.
  - Bước 1: bỏ câu hỏi về giao diện.
  - Sau bước tạo nhánh: clone vào thư mục tạm, đọc và làm theo `$d/devsetup/plugins/kit/skills/product-init/SKILL.md`.
  - Bước installer: thêm `--ui` theo platform PO đã chọn.
  - Bước commit: thêm đúng ba file hồ sơ. Vẫn chỉ tạo draft PR, không merge.
  - Bước cuối: hướng dẫn PO từng bước để merge PR và mở session mới, rồi dừng.

- [ ] **Step 4:** Cập nhật `README.md` (mục "Cài nhanh" và bảng tài liệu nếu cần) và `docs/usage.md` (dùng `/kit:product-init` để cập nhật hồ sơ, chỉ Cách A).

- [ ] **Step 5:** Chạy 3 file test → PASS.

- [ ] **Step 6:** Commit `docs: prompt cài hỏi PO và sinh hồ sơ sản phẩm`.

### Task 3: Rule đối chiếu khi review

**Files:**
- Modify: `plugins/kit/rules.md` (mục "Review trước khi push", bước 3)
- Test: `tests/test_product_init.py`

- [ ] **Step 1: Thêm vào test**

```python
assert "PRODUCT.md" in (KIT / "plugins" / "kit" / "rules.md").read_text(encoding="utf-8")
```

- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3:** Thêm một câu: trước khi sửa lỗi, đối chiếu diff với spec của feature trong `docs/superpowers/specs/` và `PRODUCT.md` nếu có; lệch thì ghi vào báo cáo.
- [ ] **Step 4:** Chạy 3 file test → PASS.
- [ ] **Step 5:** Commit `feat: review đối chiếu diff với hồ sơ sản phẩm`.

### Task 4: Chạy thử

- [ ] **Step 1:** Trong scratchpad, tạo một repo trống và một repo đã có `PRODUCT.md`. Cho subagent làm theo `SKILL.md`, đóng vai PO với mô tả "ứng dụng ngân hàng" và trả lời bằng text.
- [ ] **Step 2:** Kiểm tra: đúng ba file; nội dung cũ còn nguyên; mỗi mục có nhãn nguồn, câu bỏ qua ghi `[Còn thiếu]`; không có file code.
- [ ] **Step 3:** Sửa `SKILL.md` nếu lệch, commit. Ghi rõ phần chưa thử được: `AskUserQuestion` và prompt cài đầu-cuối trên session cloud thật.
