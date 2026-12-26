# Thiết kế: khởi tạo hồ sơ dự án khi cài devsetup

## Mục đích
Sau khi cài devsetup bằng prompt, repo có đủ công cụ và đủ tài liệu để bắt đầu phát triển ứng dụng. Agent đối chiếu tài liệu đó khi thiết kế và code.

## Mục tiêu
- Agent cài đặt hỏi bộ câu hỏi, rồi sinh các file md phù hợp với repo.
- Chạy được cho repo mới và repo cũ, ở Cách A và B.

## Không làm (đề xuất, chưa được xác nhận)
- Không dựng khung code ứng dụng trong bước cài.
- Không chép rule chung của kit vào repo.
- Cách C (setup script) không chạy prompt cài nên không có bước này.

## Phương án đã cân nhắc
| Phương án | Được | Mất | Kết quả |
|---|---|---|---|
| A. Template trống do installer chép | Ít code | File dễ bị bỏ trống | Loại |
| B. Agent phỏng vấn rồi sinh file | Nội dung thật, khớp repo | Thêm một skill phải bảo trì | Chọn |
| C. GitHub Spec Kit | Quy trình đầy đủ | Trùng với superpowers | Loại |

## Luồng trong prompt cài
1. Đọc repo (README, manifest, code) để không hỏi điều đã có.
2. Phỏng vấn: mỗi vòng tối đa 3 câu, chỉ hỏi phần còn thiếu. Chủ đề: sản phẩm, người dùng, mục tiêu và non-goals, platform, stack, feature đầu tiên, constraint.
3. Chạy installer, có `--ui` nếu có giao diện.
4. Sinh file, cho người dùng xem và sửa.
5. Đề xuất công cụ theo stack (test, lint, CI, MCP). Chỉ cài khi người dùng đồng ý.
6. Commit, push, tạo draft PR như hiện nay.

## File sinh ra
| File | Nội dung |
|---|---|
| `PRODUCT.md` | Theo schema của `impeccable init` (Platform, Stack, Users, Product Purpose, ...), thêm Goals và Non-goals |
| `docs/requirements.md` | Feature, acceptance criteria, ưu tiên |
| `docs/architecture.md` | Cấu trúc, lệnh build và test, constraint |
| `.claude/rules/project.md` | Rule riêng của repo và mục lục tới các file trên |

- Dùng `PRODUCT.md` vì `impeccable` (bản đã ghim, `reference/init.md`) đọc và ghi file này. Hai file mô tả sản phẩm sẽ lệch nhau.
- Không tạo `DESIGN.md` ở bước cài; quy trình giao diện tạo nó sau.
- File đã có thì không ghi đè, chỉ bổ sung sau khi hỏi.
- Điều chưa được xác nhận ghi là `Chưa rõ`. Agent gặp mục này thì hỏi, không đoán.

## Skill
Phiên cài chưa nạp plugin. Vì vậy quy trình nằm trong `plugins/kit/skills/project-init/SKILL.md`, và prompt cài đọc file này từ bản clone. Ở các session sau, gọi `/kit:project-init` để cập nhật. Phiên cài có sẵn skill phù hợp thì được dùng thêm.

## Thay đổi trong devsetup
- Thêm skill `project-init`.
- Sửa prompt cài trong `docs/install.md`: thêm bước 1, 2, 4, 5 và cho phép dừng để hỏi.
- `plugins/kit/rules.md`: khi review, nếu có `docs/requirements.md` thì đối chiếu diff với acceptance criteria.
- Cập nhật `README.md` và `docs/usage.md`.

## Kiểm thử
- `python3 tests/test_install.py` và `python3 tests/test_review_gate.py`.
- Chạy prompt cài trên một repo trống và một repo đã có code, kiểm tra bốn file và việc không ghi đè.

## Giới hạn
Đối chiếu tài liệu là chỉ dẫn, không phải cổng chặn: agent vẫn có thể bỏ sót.
