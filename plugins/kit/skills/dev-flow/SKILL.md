---
name: dev-flow
description: Quy trình phát triển phần mềm dùng superpowers, ponytail, Trail of Bits và các plugin review. Chỉ chạy khi người dùng gõ /kit:dev-flow.
argument-hint: "[feature|bugfix|hotfix|audit] <mô tả>"
disable-model-invocation: true
---

# Dev flow

Yêu cầu: $ARGUMENTS

Xác định loại việc từ từ đầu tiên. Nếu không có, tự phân loại và nói rõ đã chọn loại nào.
Dùng tiếng Việt với người dùng; code, commit, PR dùng theo quy ước của repo.

## Luôn áp dụng
- Đọc CLAUDE.md của repo trước. Làm trên nhánh riêng, không commit thẳng vào nhánh mặc định.
- Repo có thể đang chạy production: không restart, deploy, migrate hay xoá dữ liệu khi chưa được đồng ý.
- Dừng và chờ người dùng ở mỗi dấu **[DUYỆT]**.

## feature
1. `superpowers:brainstorming`: làm rõ yêu cầu và thiết kế. **[DUYỆT]**
2. `superpowers:writing-plans`: kế hoạch chia task nhỏ. **[DUYỆT]**
3. `superpowers:using-git-worktrees`, rồi `superpowers:executing-plans` kèm `superpowers:test-driven-development`.
   Dùng `superpowers:subagent-driven-development` chỉ khi các task độc lập và người dùng đồng ý vì tốn token.
4. `ponytail:ponytail-review`: bỏ phần thừa.
5. Mục "Review" bên dưới.
6. `superpowers:verification-before-completion`, rồi `superpowers:finishing-a-development-branch`. **[DUYỆT]** trước khi push hoặc mở PR.

## bugfix
1. `superpowers:systematic-debugging`: tìm nguyên nhân gốc trước khi sửa.
2. `superpowers:test-driven-development`: test tái hiện lỗi phải fail trước.
3. `variant-analysis:variant-analysis` nếu lỗi có thể lặp ở chỗ khác.
4. Mục "Review", rồi bước 6 của feature.

## hotfix
1. Sửa nhỏ nhất có thể, kèm một test tái hiện. **[DUYỆT]** trước khi deploy.
2. Mục "Review". Ghi lại việc còn nợ.

## Review
Làm theo mục "Review trước khi push" trong quy tắc đầu phiên của plugin `kit`. Thiết kế API hoặc cấu hình mới: thêm `sharp-edges:sharp-edges`.

## audit
1. `/insecure-defaults:audit`
2. `static-analysis:semgrep` (tắt metrics: `--metrics=off`)
3. `supply-chain-risk-auditor:supply-chain-risk-auditor`
4. Báo cáo theo mức độ nghiêm trọng, ghi rõ phần chưa kiểm tra. Không tự sửa.
