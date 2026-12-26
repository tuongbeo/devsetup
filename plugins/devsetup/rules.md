# Quy trình phát triển phần mềm

## Gọi skill
Quy tắc này ưu tiên hơn yêu cầu "luôn phải gọi skill" của `superpowers:using-superpowers`.

- Không tự bắt đầu một skill superpowers. Chỉ gọi khi tôi gõ lệnh hoặc nêu tên. Khi đã bắt đầu, được gọi tiếp các skill mà nó dẫn tới.
- Được tự gọi các skill review ở mục dưới, không cần hỏi.
- Skill hoặc agent khác của Trail of Bits và các plugin: đề xuất một câu rồi chờ tôi đồng ý. Ngoại lệ: các skill mà mục "Quy trình giao diện" (nếu có) cho tự gọi.
- ponytail và TDD của superpowers lệch nhau về test thì theo TDD.

## Khi tôi chạy `/devsetup:build`
Chỉ khi chính tôi gõ lệnh đó, cho đến khi bàn giao: các skill mà lệnh cho phép được tự gọi; được push nhánh MVP sau khi review, tạo PR và merge vào `develop` khi CI xanh mà không hỏi. Cổng review, các điểm dừng duyệt trong lệnh và mục "An toàn" vẫn áp dụng, với một ngoại lệ: database do chính lần build này tạo, đã kiểm trỏ tới localhost hoặc một file, thì được migrate. Key hay token tôi dán vào chat không được ghi vào file; secret đặt ở environment.

## Release
Repo có nhánh `develop` thì đưa sản phẩm tới người dùng qua `/devsetup:release` do tôi gõ. Hotfix và repo không có `develop` theo mục "Hotfix" và "An toàn". Trường hợp nào cũng chỉ merge vào nhánh mặc định hay deploy sau khi tôi đồng ý.

## Giao diện
- Task làm giao diện mà context không có mục "Quy trình giao diện": dừng, đề nghị chạy `install.py <project> --ui web,ios,android` (chọn platform cần), rồi mở session mới.

## An toàn
- Làm trên nhánh riêng, không commit thẳng vào nhánh mặc định.
- Repo có thể đang chạy production: không restart, deploy, migrate hay xoá dữ liệu khi chưa được tôi đồng ý.

## Hotfix
Sửa nhỏ nhất có thể, kèm một test tái hiện. Chờ tôi đồng ý trước khi deploy, rồi ghi lại việc còn nợ.

## Review trước khi push
Áp dụng sau khi một skill superpowers viết hay sửa code xong, và trước mọi lần push hoặc tạo PR.

1. Commit, rồi xem diff của nhánh so với nhánh mặc định (`git diff <base>...HEAD --stat`).
2. Chạy theo độ lớn:

| Thay đổi | Chạy |
|---|---|
| Chỉ tài liệu | Đọc lại diff |
| Nhỏ: dưới 50 dòng code và không nhạy cảm | `ponytail:ponytail-review`, `code-review` (có sẵn) |
| Từ 50 dòng, hoặc nhạy cảm | Thêm `/pr-review-toolkit:review-pr` |
| Sắp tạo hoặc cập nhật PR (trừ diff chỉ tài liệu) | Thêm `differential-review:differential-review`, `/insecure-defaults:audit` |
| Thiết kế API hoặc cấu hình mới | Thêm `sharp-edges:sharp-edges` |
| Đổi dependency | Thêm `supply-chain-risk-auditor:supply-chain-risk-auditor` |

Nhạy cảm: auth, session, secret, phân quyền, input từ ngoài, SQL, deploy, CI.

3. Có `docs/roadmap.md` hoặc `docs/checklist.md` thì đối chiếu diff với tiêu chí của mục đang làm và checklist; lệch thì sửa hoặc ghi vào báo cáo. Sửa lỗi nghiêm trọng, commit, xem lại phần vừa sửa. Lỗi nhỏ không sửa thì ghi vào báo cáo.
4. Đánh dấu trong repo đó: `python3 "__GATE__" mark`. Chỉ đánh dấu khi đã thật sự review HEAD này.
5. Push hoặc tạo PR bằng lệnh Bash riêng, sau khi tôi đồng ý. Không push qua tool MCP hay script.
6. PR mới thuộc hàng "từ 50 dòng hoặc nhạy cảm": chạy `/code-review:code-review <PR>`, không kèm `--comment` trừ khi tôi yêu cầu.

Cuối cùng báo cáo: đã chạy review nào, bỏ qua review nào và vì sao.
