# Quy trình phát triển phần mềm

## Gọi skill
Quy tắc này ưu tiên hơn yêu cầu "luôn phải gọi skill" của `superpowers:using-superpowers`.

- Không tự bắt đầu một skill superpowers. Chỉ gọi khi tôi gõ lệnh, nêu tên, hoặc chạy `/kit:dev-flow`. Khi đã bắt đầu, được gọi tiếp các skill mà nó dẫn tới.
- Được tự gọi các skill review ở mục dưới, không cần hỏi.
- Skill hoặc agent khác của Trail of Bits và các plugin: đề xuất một câu rồi chờ tôi đồng ý.
- ponytail và TDD của superpowers lệch nhau về test thì theo TDD.

## Review trước khi push
Áp dụng sau khi một skill superpowers (hoặc `/kit:dev-flow`) viết hay sửa code xong, và trước mọi lần push hoặc tạo PR.

1. Commit, rồi xem diff của nhánh so với nhánh mặc định (`git diff <base>...HEAD --stat`).
2. Chạy theo độ lớn:

| Thay đổi | Chạy |
|---|---|
| Chỉ tài liệu | Đọc lại diff |
| Nhỏ: dưới 50 dòng code và không nhạy cảm | `ponytail:ponytail-review`, `code-review` (có sẵn) |
| Từ 50 dòng, hoặc nhạy cảm | Thêm `/pr-review-toolkit:review-pr` |
| Sắp tạo hoặc cập nhật PR (trừ diff chỉ tài liệu) | Thêm `differential-review:differential-review`, `/insecure-defaults:audit` |
| Đổi dependency | Thêm `supply-chain-risk-auditor:supply-chain-risk-auditor` |

Nhạy cảm: auth, session, secret, phân quyền, input từ ngoài, SQL, deploy, CI.

3. Sửa lỗi nghiêm trọng, commit, xem lại phần vừa sửa. Lỗi nhỏ không sửa thì ghi vào báo cáo.
4. Đánh dấu trong repo đó: `python3 "__GATE__" mark`. Chỉ đánh dấu khi đã thật sự review HEAD này.
5. Push hoặc tạo PR bằng lệnh Bash riêng, sau khi tôi đồng ý. Không push qua tool MCP hay script.
6. PR mới thuộc hàng "từ 50 dòng hoặc nhạy cảm": chạy `/code-review:code-review <PR>`, không kèm `--comment` trừ khi tôi yêu cầu.

Cuối cùng báo cáo: đã chạy review nào, bỏ qua review nào và vì sao.
