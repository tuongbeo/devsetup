# Thiết kế: khởi tạo hồ sơ sản phẩm khi cài devsetup

## Mục đích
PO mô tả sản phẩm muốn làm. Agent hỏi, sinh các file md, hoàn tất cài bộ skill của devsetup rồi dừng. Agent ở các session sau đối chiếu các file này khi thiết kế và code.

Trọng tâm là sản phẩm: làm gì, cho ai, vì sao, đo thành công bằng gì. Kỹ thuật là phần phụ do agent đề xuất.

## Người dùng
PO, không giả định biết kỹ thuật.

- Câu hỏi dùng ngôn ngữ nghiệp vụ, không dùng thuật ngữ kỹ thuật chưa giải thích.
- Stack và kiến trúc do agent đề xuất kèm lý do ngắn; PO chỉ xác nhận.
- Việc PO phải tự làm (ví dụ merge PR) được hướng dẫn từng bước.

## Không làm
- Không dựng khung code ứng dụng.
- Không cài công cụ ngoài bộ plugin devsetup đã có (test, lint, CI, MCP riêng của project).
- Không chép rule chung của kit vào repo (trừ Cách B vốn đã chép bản gọn).
- Cách C (setup script) không chạy prompt cài nên không có bước này.

## Phương án đã cân nhắc
| Phương án | Được | Mất | Kết quả |
|---|---|---|---|
| A. Template trống do installer chép | Ít code | File dễ bị bỏ trống | Loại |
| B. Agent phỏng vấn rồi sinh file | Nội dung thật, khớp repo | Thêm một skill phải bảo trì | Chọn |
| C. GitHub Spec Kit | Quy trình đầy đủ | Trùng với superpowers | Loại |
| D. Nhúng [Product-Manager-Skills](https://github.com/deanpeters/Product-Manager-Skills) | Nhiều skill PM có sẵn | License CC BY-NC-SA 4.0, ràng buộc dùng thương mại | Loại; chỉ mượn ý tưởng, không chép nội dung |

## Luồng
1. PO mô tả sản phẩm bằng lời. Agent đọc thêm repo nếu đã có code.
2. Hỏi mức độ: prototype, nội bộ hay production. Mức độ quyết định độ sâu.
3. Hỏi theo vòng, mỗi vòng tối đa 3 câu, single hoặc multiple choice, có "Other" và "Chưa biết, đề xuất giúp". Đáp án sinh từ mô tả của PO. Câu đã có câu trả lời thì bỏ. Dùng `AskUserQuestion`; agent không có tool này thì đánh số bằng text.
4. Lưu câu trả lời sau mỗi vòng, để phiên bị gián đoạn hỏi tiếp được.
5. Đề xuất stack và kiến trúc, PO xác nhận.
6. Tóm tắt lại, PO sửa.
7. Chạy installer (có `--ui` nếu sản phẩm có giao diện), sinh file.
8. Commit, push, tạo draft PR, cài plugin (cloud: hook tự cài ở session mới). Dừng.

## Bộ câu hỏi
Câu lõi (đề xuất, ghép từ Jobs-to-be-Done, Working Backwards, Shape Up, arc42). PO được bỏ qua câu chưa biết; câu đó ghi là `[Còn thiếu]`.

1. Ai dùng, trong tình huống nào?
2. Hiện họ làm việc đó bằng cách nào, khó ở đâu?
3. Vì sao họ chọn sản phẩm này thay vì cách hiện tại?
4. Ra mắt xong, đo thành công bằng con số hoặc dấu hiệu nào?
5. Điều gì nếu sai thì sản phẩm thất bại (giả định rủi ro nhất), kiểm chứng bằng cách nào?
6. Bản đầu gồm gì, cái gì để sau, cái gì cố ý không làm?
7. Người dùng dùng trên đâu (web, iOS, Android), có hệ thống sẵn có nào phải dùng chung không?
8. Có dữ liệu nhạy cảm hoặc yêu cầu pháp lý nào không?

| Loại sản phẩm | Hỏi thêm |
|---|---|
| Website, landing page | Hành động chính của khách, nguồn nội dung, SEO |
| Web app, admin | Vai trò và quyền của từng vai trò, flow chính, dữ liệu chính |
| Mobile | Dùng khi mất mạng không, cần camera, vị trí, thông báo không |
| API, backend | Hệ thống nào gọi, xác thực ra sao, lượng dùng dự kiến |
| CLI, library | Ai gọi, có cần tương thích bản cũ không, phát hành ra sao |
| AI agent, MCP | Agent làm việc gì, việc nào cần người duyệt, đánh giá kết quả ra sao |

Sản phẩm thuộc nhiều loại thì ghép module, ưu tiên loại chính. Lĩnh vực bị quản lý (ngân hàng, y tế): agent hỏi, không tự khẳng định quy định nào áp dụng.

## File sinh ra
| File | Nội dung | Cập nhật khi |
|---|---|---|
| `PRODUCT.md` | Schema của `impeccable init`, thêm Goals, Non-goals, Value Proposition, Success Metrics, Riskiest Assumptions, Roadmap (Now, Next, Later) | Đổi phạm vi hoặc mục tiêu |
| `docs/architecture.md` | Stack, cấu trúc, lệnh build và test, constraint | Đổi stack hoặc kiến trúc |
| `.claude/rules/project.md` | Rule riêng của repo và mục lục | PO hoặc dev sửa agent về một điểm lặp lại |

- Không có `requirements.md`: yêu cầu của từng feature nằm ở spec trong `docs/superpowers/specs/`.
- Không có `goal.md`: Goals nằm trong `PRODUCT.md`.
- Dùng `PRODUCT.md` vì `impeccable` (bản đã ghim, `reference/init.md`) đọc và ghi file này.
- Không tạo `DESIGN.md` ở bước này; quy trình giao diện tạo sau.
- File đã có thì không ghi đè, chỉ bổ sung sau khi hỏi.
- Mỗi mục ghi nguồn: `[PO]`, `[Đề xuất]`, `[Giả định]` hoặc `[Còn thiếu]`. Agent gặp `[Giả định]` hoặc `[Còn thiếu]` ảnh hưởng tới việc đang làm thì hỏi.
- Câu hỏi kỹ thuật theo loại sản phẩm được rút gọn; phần còn lại agent đề xuất vào `docs/architecture.md`.
- `project.md` yêu cầu: thay đổi chạm tới nội dung ba file thì đề xuất sửa trong cùng PR.

## Thay đổi trong devsetup
- Thêm `plugins/kit/skills/product-init/SKILL.md` (quy trình) và `questions.md` (bộ câu hỏi).
- Sửa prompt cài trong `docs/install.md`: nhận mô tả sản phẩm, đọc `SKILL.md` từ bản clone (phiên cài chưa nạp plugin), cho phép dừng để hỏi.
- `plugins/kit/rules.md`: khi review, đối chiếu diff với spec của feature và `PRODUCT.md`.
- Cập nhật `README.md` và `docs/usage.md`. Session sau gọi `/kit:product-init` để cập nhật hồ sơ.

## Kiểm thử
- `python3 tests/test_install.py` và `python3 tests/test_review_gate.py`.
- Chạy prompt cài trên repo trống và repo đã có code: kiểm tra ba file, việc không ghi đè, và việc dừng sau khi cài.

## Giới hạn
Đối chiếu tài liệu là chỉ dẫn, không phải cổng chặn: agent vẫn có thể bỏ sót.
