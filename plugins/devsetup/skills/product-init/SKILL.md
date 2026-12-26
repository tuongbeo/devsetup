---
name: product-init
description: Phỏng vấn PO về sản phẩm rồi sinh hồ sơ (PRODUCT.md, roadmap, checklist) để agent phát triển theo
disable-model-invocation: true
---

# Khởi tạo hồ sơ sản phẩm

PO mô tả sản phẩm và duyệt một lần. Mục tiêu: sau đó agent phát triển được mà gần như không phải hỏi lại.
Bước này không viết code ứng dụng.

## Người trả lời là PO
- Không giả định PO biết kỹ thuật. Hỏi bằng ngôn ngữ nghiệp vụ; thuật ngữ nào phải dùng thì giải thích một câu.
- Stack và kiến trúc do bạn đề xuất kèm lý do ngắn, PO chỉ xác nhận.
- Việc PO phải tự làm thì hướng dẫn từng bước.

## Các bước
1. Lấy mô tả sản phẩm. Chưa có thì hỏi, không tự bịa. Repo đã có code hoặc tài liệu thì đọc trước (mục "Subagent").
2. Đọc `.claude/product-init-answers.md` nếu có: đó là câu trả lời của phiên trước, không hỏi lại.
3. Hỏi theo `questions.md` (cùng thư mục với file này), câu mức độ hỏi đầu tiên.
   - Mỗi vòng tối đa 3 câu, single hoặc multiple choice, đáp án soạn từ chính mô tả của PO.
   - Mỗi câu cho phép "Other" và "Chưa biết, đề xuất giúp".
   - Dùng `AskUserQuestion` (tự có "Other"). Không có tool này thì đánh số bằng text và chờ trả lời.
   - Câu đã có câu trả lời trong mô tả hoặc repo thì bỏ.
   - Sau mỗi vòng ghi câu trả lời vào `.claude/product-init-answers.md`. Không commit file này.
4. Đề xuất stack và chia MVP. Tóm tắt toàn bộ, PO sửa và duyệt.
5. Sinh sáu file dưới đây, cho một subagent review (mục "Subagent"), sửa lỗi, cho PO xem, rồi xoá
   `.claude/product-init-answers.md`.

PO dán key, mật khẩu hay token vào chat: không ghi vào bất kỳ file nào, nhắc PO đổi key đó và đặt key mới
vào secret của environment.

## Subagent
Subagent không hỏi được PO: phỏng vấn và duyệt luôn do bạn làm.

- Repo đã có code: trước khi phỏng vấn, giao một subagent (model `sonnet`) chỉ đọc code, trả về stack, tính năng
  đã có, lệnh chạy và test, kèm file làm dẫn chứng. Tài liệu trong repo (người dùng, mục tiêu, constraint) bạn tự
  đọc.
- Sinh xong sáu file, trước khi cho PO xem: giao một subagent mới (model `opus`) review. Đưa cho nó sáu file, mô tả
  ban đầu, câu trả lời của PO và kết quả đọc code. Nó tìm: tiêu chí không kiểm được, mâu thuẫn, phụ thuộc sai trong roadmap, giả định không gắn
  nhãn, thiếu trạng thái lỗi, rủi ro dữ liệu. Mỗi lỗi phải có dẫn chứng. Nó không thêm tính năng, không sửa file.
- Bạn sửa lỗi có dẫn chứng trong phần mới viết; lỗi ở nội dung có từ trước thì hỏi PO. Chỗ cần PO quyết thì hỏi,
  tối đa một vòng 3 câu, phần còn lại ghi `[Còn thiếu]` và nêu trong báo cáo. Review một lần.
- Model không dùng được thì giao subagent model mặc định. Không có tool subagent thì tự làm theo các gạch đầu dòng
  trên. Cả hai trường hợp nói rõ trong báo cáo.

## Sáu file
File đã có thì giữ nguyên nội dung cũ; hỏi PO một lần, sau khi PO duyệt tóm tắt, rồi mới bổ sung. Nội dung cũ
mâu thuẫn với câu trả lời mới thì hỏi PO bên nào đúng và ghi chú bên còn lại là đã thay, không xoá.
Chạy ngoài prompt cài thì commit sáu file trên nhánh riêng. Đã có `origin/develop` thì tạo nhánh đó từ
`origin/develop` (đọc hồ sơ ở đó) và mở PR vào `develop`.

Trong `PRODUCT.md`, mỗi mục (heading) ghi nguồn: `[PO]` PO trả lời; `[Đề xuất]` bạn đề xuất, gồm cả câu PO
chọn "Chưa biết, đề xuất giúp"; `[Giả định]` bạn suy ra, PO chưa xác nhận; `[Còn thiếu]` PO bỏ qua.
Không tự khẳng định quy định pháp lý nào áp dụng.

### `PRODUCT.md`
Theo schema của `impeccable`, giữ nguyên tên heading và dòng marker:

```markdown
<!-- impeccable:product-schema 1 -->
## Platform
## Stack
## Users
## Product Purpose
## Positioning
## Operating Context
## Capabilities and Constraints
## Brand Commitments
## Evidence on Hand
## Product Principles
## Accessibility & Inclusion
## Goals
## Non-goals
## Value Proposition
```

`## Platform` chỉ ghi một giá trị `web`, `ios`, `android` hoặc `adaptive`, không kèm nhãn nguồn. Sản phẩm
không có giao diện thì bỏ mục này.

### `docs/roadmap.md`
Mỗi MVP là `## MVP n: <mục tiêu>`, mục xếp theo: nền tảng, tính năng chính, tính năng bổ sung, trải nghiệm,
phát hành (chỉ chuẩn bị; deploy là việc riêng, cần PO đồng ý). MVP 1 là phần nhỏ nhất dùng được. Mỗi mục đủ rõ để làm mà không phải hỏi.

Ngay dưới mỗi heading MVP có một dòng `Nghiệm thu: chưa`. Sản phẩm có giao diện thì mục đầu tiên của MVP 1 là
`M0 Khung giao diện` (người dùng xem và duyệt screenshot), các mục có màn hình phụ thuộc nó.

```markdown
- [ ] M1-03 Chuyển tiền giữa hai tài khoản
  - Phụ thuộc: M1-01 (hoặc `không`)
  - Tiêu chí: <điều người dùng làm được và kết quả nhìn thấy>
```

Trạng thái: `[ ]` chưa làm, `[~]` đang làm, `[x]` xong, `[!]` bị chặn (kèm lý do).

### `docs/checklist.md`
Chép đủ các luật sau, thêm luật riêng của sản phẩm nếu PO nêu:

```markdown
# Một mục chỉ được đánh dấu xong khi
- Đạt mọi tiêu chí của mục, đã kiểm end-to-end như người dùng.
- Logic mới có test; toàn bộ test qua.
- Màn hình có trạng thái trống, đang tải, lỗi; trạng thái trống nói rõ bước tiếp theo.
- Tính năng phức tạp (nhiều bước, thao tác không hiển nhiên hoặc khó hoàn tác) có hướng dẫn lần đầu: bỏ qua
  được, hiện một lần, mở lại được, dùng chung một component.
- Đạt WCAG 2.2 AA.
- Input từ ngoài được kiểm tra; secret không nằm trong repo.
- App iOS, Android: repo có project mở được (`.xcodeproj` cho iOS, Gradle project cho Android) và build ra bản
  cài được.
```

Sản phẩm không có giao diện thì bỏ các luật về màn hình; không phải app mobile thì bỏ luật iOS, Android.

### `docs/architecture.md`
Stack và lý do, cấu trúc thư mục dự kiến, lệnh chạy và test, constraint, dịch vụ ngoài và tên biến chứa key
(không ghi giá trị), cái nào đang dùng dữ liệu giả.

### `docs/decisions.md`
Nhật ký: ngày, quyết định agent tự chọn và lý do, câu đã phải hỏi PO, mục bị chặn. Khi khởi tạo ghi các đề
xuất PO đã duyệt.

### `.claude/rules/project.md`
Ngắn, được nạp mọi session:

```markdown
# Hồ sơ sản phẩm
- `PRODUCT.md`: sản phẩm gì, cho ai. Đọc trước khi thêm tính năng.
- `docs/roadmap.md`: việc cần làm và trạng thái.
- `docs/checklist.md`: thế nào mới là xong.
- `docs/architecture.md`: stack, lệnh, constraint.
- `docs/decisions.md`: quyết định đã chọn.

Thay đổi chạm tới nội dung các file trên thì sửa file đó trong cùng PR. Đổi tiêu chí hay phạm vi trong
roadmap cần PO yêu cầu.
```
