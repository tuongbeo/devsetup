---
name: build
description: Tự phát triển MVP hiện tại theo docs/roadmap.md rồi bàn giao, hạn chế hỏi PO
disable-model-invocation: true
---

# Phát triển theo roadmap

Chưa có `docs/roadmap.md`: dừng, đề nghị người dùng chạy `/devsetup:product-init`.

Người dùng gõ lệnh này nghĩa là đã cho phép các việc ở mục "Được tự làm", cho đến khi bàn giao MVP.

## Trước khi làm
Đọc `PRODUCT.md`, `docs/roadmap.md`, `docs/checklist.md`, `docs/architecture.md`, `docs/decisions.md`
và `git log`. MVP hiện tại là MVP đầu tiên còn mục chưa `[x]`. Làm trên nhánh `mvp-<n>` (có rồi thì dùng tiếp,
chưa có thì tạo từ nhánh mặc định đã cập nhật). MVP trước chưa được merge thì dừng và nói cho PO.
Đã có code thì chạy app và test; đang hỏng thì sửa trước.

## Vòng lặp
1. Lấy mục `[~]`; không có thì mục `[ ]` đầu tiên đã đủ phụ thuộc. Đánh dấu `[~]`.
2. Mục lớn hoặc mơ hồ (nhiều màn hình, có tiền, phân quyền, dữ liệu nhạy cảm, hoặc nhiều cách hiểu) thì tự
   viết spec ngắn trong `docs/superpowers/specs/` và thêm đường dẫn vào mục. Không chờ duyệt.
3. Làm theo TDD. Đối chiếu tiêu chí của mục và `docs/checklist.md`; kiểm end-to-end như người dùng.
4. Đánh dấu `[x]`, commit, review theo quy tắc của kit (đánh dấu bằng `review-gate.py mark`), push nhánh
   `mvp-<n>`. Review ra lỗi thì sửa xong mới sang mục khác.
5. Lặp lại, không dừng giữa các giai đoạn để hỏi "có làm tiếp không".

Trong roadmap chỉ đổi trạng thái, đường dẫn spec và lý do chặn. Đổi tiêu chí hay phạm vi cần PO yêu cầu.

## Khi nào hỏi
Chỉ khi: tốn tiền, thiếu tài khoản hoặc key mà dữ liệu giả không thay được, pháp lý, deploy, xoá dữ liệu,
đổi phạm vi, hoặc các cách hiểu cho ra sản phẩm khác nhau. Việc khác tự quyết và ghi vào
`docs/decisions.md`.

Không chờ PO trả lời để làm tiếp: đánh mục là `[!]` kèm lý do, ghi câu hỏi vào `docs/decisions.md`, làm mục
không phụ thuộc nó. Trạng thái `[!]` cũng được commit và push. Câu nào lẽ ra hỏi được lúc khởi tạo thì ghi rõ "nên hỏi từ đầu".

## Được tự làm
- Gọi skill test-driven-development, systematic-debugging, verification-before-completion, các skill review
  và skill giao diện.
- Push nhánh `mvp-<n>` sau khi review, và tạo PR khi bàn giao.
- Không chờ duyệt screenshot khung giao diện; component tự viết thì ghi lý do vào `docs/decisions.md`.

Không dùng brainstorming, writing-plans, finishing-a-development-branch: các skill này dừng chờ duyệt.
Vẫn giữ cổng review, và không deploy, restart, migrate, xoá dữ liệu hay merge khi chưa được đồng ý. Database local tạo riêng để
phát triển thì được tạo bảng và migrate.

## Bàn giao
Khi không còn mục nào làm được trong MVP (xong hết, hoặc phần còn lại đều `[!]` hay phụ thuộc mục `[!]`):
review toàn MVP, push, tạo một PR gồm screenshot (nếu có giao diện), việc đã làm, mục bị chặn và việc PO cần cung cấp, quyết
định tự chọn, cách dùng thử. Hướng dẫn PO merge từng bước, rồi dừng.
