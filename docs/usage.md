# Sử dụng

Về [README](../README.md).

## Từ ý tưởng tới sản phẩm (chỉ Cách A)

| Lệnh | Việc |
|---|---|
| `/devsetup:product-init` | Phỏng vấn, sinh hoặc cập nhật hồ sơ: `PRODUCT.md`, roadmap, checklist, architecture, decisions. Một subagent review hồ sơ trước khi bạn duyệt. [Prompt cài](install.md#nhờ-ai-agent-cài-cách-a-hoặc-b) đã chạy bước này một lần |
| `/devsetup:build` | Làm MVP kế tiếp: bạn duyệt spec, Claude code theo TDD, merge vào `develop`; lần chạy sau bạn nghiệm thu, đưa feedback rồi mới sang MVP mới |
| `/devsetup:build 3` | Như trên cho MVP 3, khi các phụ thuộc đã xong |
| `/devsetup:build all` | Duyệt toàn bộ spec một lần, làm mọi MVP, nghiệm thu ở cuối |
| `/devsetup:release` | Tạo PR `develop` → nhánh mặc định; bạn đồng ý thì merge và deploy |

Luồng mỗi MVP: superpowers `brainstorming` (spec) → `writing-plans` → `subagent-driven-development` (TDD) →
review của devsetup → PR vào `develop`, CI xanh thì merge. Sản phẩm có giao diện luôn dừng để bạn duyệt khung giao
diện trước. `develop` được tạo ở lần `build` đầu. Tốn nhiều token hơn làm trực tiếp vì mỗi task có subagent riêng.

Ngoài các điểm duyệt, Claude chỉ hỏi về tiền, key, pháp lý, deploy, xoá dữ liệu hoặc đổi phạm vi. Session dừng giữa
chừng thì gõ lại lệnh, tiến độ nằm trong roadmap. Claude merge vào `develop` chỉ dựa trên quy tắc; muốn chặn cứng
nhánh mặc định thì bật branch protection trên GitHub.

## Gọi skill (cần plugin superpowers)

Claude **không tự** bắt đầu skill superpowers, bạn phải gõ lệnh. Các skill sau tự nối tiếp.

| Việc | Gõ |
|---|---|
| Feature mới | `/superpowers:brainstorming` |
| Bugfix | `/superpowers:systematic-debugging` |
| Hotfix | Không cần skill: nói rõ là hotfix. Claude sửa nhỏ nhất, kèm test tái hiện, chờ bạn đồng ý mới deploy |

Skill review bên dưới Claude được tự chạy. Skill khác của Trail of Bits và plugin: Claude đề xuất rồi chờ bạn, trừ các skill giao diện trong profile `--ui`.

Với Cách B, C: thêm plugin tại https://claude.ai/customize/plugins. Skill nào chưa cài thì Claude dùng
`code-review` có sẵn và ghi rõ đã bỏ qua gì.

## Quy trình khi có giao diện (profile `--ui`)

1. **Khung:** research, sitemap, `impeccable`, dựng 3-5 trang và styleguide, bạn duyệt screenshot.
2. **Từng feature:** phân cỡ S, M, L; cổng kiểm tăng theo cỡ.
3. **Trước release:** `impeccable` critique và audit toàn app. Không có bước test với người thật.

Bốn skill chỉ bạn gọi được, Claude đề nghị khi cần: `prototype`, `learn-taste`, `pick-ui-library`, `review-animations`.

## Review trước khi push

| Thay đổi | Claude chạy |
|---|---|
| Chỉ tài liệu | Đọc lại diff |
| Dưới 50 dòng code, không nhạy cảm | `ponytail:ponytail-review`, `code-review` |
| Từ 50 dòng, hoặc nhạy cảm | Thêm `/pr-review-toolkit:review-pr` |
| Sắp tạo hoặc cập nhật PR (trừ diff chỉ tài liệu) | Thêm `differential-review`, `/insecure-defaults:audit` |
| Thiết kế API hoặc cấu hình mới | Thêm `sharp-edges` |
| Đổi dependency | Thêm `supply-chain-risk-auditor` |

*Nhạy cảm:* auth, session, secret, phân quyền, input từ ngoài, SQL, deploy, CI.
Bản đầy đủ: [`plugins/devsetup/rules.md`](../plugins/devsetup/rules.md).

PR mới từ 50 dòng hoặc nhạy cảm còn được chạy `/code-review:code-review <PR>`.

Review xong, Claude đánh dấu `HEAD` bằng `review-gate.py mark` rồi mới push. Commit thêm thì phải đánh dấu lại.

## Khi bị cổng chặn từ chối

| Thông báo | Cách xử lý |
|---|---|
| `... chưa được review` | Cho Claude review, rồi chạy lệnh `mark` ghi trong thông báo. `mark` yêu cầu không còn thay đổi chưa commit |
| `Chạy lệnh push thành một lệnh riêng` | Không ghép push với commit, test hay `$(...)`. Dùng `git -C <đường dẫn> push ...` |
| `Cổng chặn không cho ...` | Push ép, xoá nhánh, `--all`, `--tags` bị cấm. Cần thật thì bạn tự gõ lệnh |

## Chỉnh mức trả lời và viết code (Cách A)

- ponytail: `/ponytail lite|full|ultra`, tắt bằng `stop ponytail`.
- caveman: `/caveman`, tắt bằng `stop caveman`.
- Mặc định của project nằm ở `env` trong `.claude/settings.json`.
