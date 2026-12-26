# Thiết kế: khởi tạo hồ sơ sản phẩm và tự phát triển theo roadmap

## Mục đích
PO mô tả sản phẩm và duyệt hồ sơ một lần. Sau đó agent tự phát triển từng MVP và bàn giao, hạn chế hỏi PO.

Thước đo của devsetup: agent phải hỏi nhiều khi đang phát triển nghĩa là phần khởi tạo chưa tốt.

## Người dùng
PO, không giả định biết kỹ thuật. Câu hỏi dùng ngôn ngữ nghiệp vụ. Stack và kiến trúc do agent đề xuất. Việc PO phải tự làm (merge PR) được hướng dẫn từng bước.

## Không làm
- Phiên cài không dựng code; code bắt đầu khi PO chạy `/devsetup:build`.
- Không có Success Metrics và Riskiest Assumptions.
- Chế độ tự phát triển chỉ có ở Cách A (cần plugin).
- Không tự deploy, xoá dữ liệu hay merge PR.

## Phương án đã cân nhắc
| Phương án | Được | Mất | Kết quả |
|---|---|---|---|
| A. Một file roadmap chứa mọi mục | PO đọc được, đơn giản | Mô tả ngắn | Chọn làm khung |
| B. Mỗi feature một spec | Chi tiết | Nhiều file | Chỉ cho mục lớn hoặc mơ hồ |
| C. GitHub Issues hoặc Kaneo | Theo dõi trực quan | Phụ thuộc dịch vụ ngoài | Loại |
| GitHub Spec Kit, Product-Manager-Skills | Có sẵn | Trùng superpowers; license CC BY-NC-SA 4.0 | Loại, không chép nội dung |

Tham khảo: [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents).

## Bộ file
| File | Nội dung | Ai cập nhật, khi nào |
|---|---|---|
| `PRODUCT.md` | Schema của `impeccable init`, thêm Goals, Non-goals, Value Proposition | Agent, khi PO đổi ý |
| `docs/roadmap.md` | MVP 1, 2, ...; từng mục và trạng thái | Agent, sau mỗi mục |
| `docs/checklist.md` | Luật để một mục được coi là xong | PO góp ý, agent thêm |
| `docs/architecture.md` | Stack, cấu trúc, lệnh chạy và test, constraint | Agent, khi đổi kiến trúc |
| `docs/decisions.md` | Quyết định tự chọn, câu đã phải hỏi, mục bị chặn | Agent, ngay khi phát sinh |
| `.claude/rules/project.md` | Rule riêng của repo và mục lục | Hiếm khi |

- `DESIGN.md` do agent tạo ở phần nền tảng của MVP 1.
- File đã có thì không ghi đè, chỉ bổ sung sau khi hỏi.
- Nội dung trong `PRODUCT.md` ghi nguồn: `[PO]`, `[Đề xuất]`, `[Giả định]` hoặc `[Còn thiếu]`.

### `docs/roadmap.md`
Mỗi MVP là một mục `## MVP n: <mục tiêu>`, xếp theo: nền tảng, tính năng chính, bổ sung, trải nghiệm, phát hành. MVP 1 là phần nhỏ nhất dùng được.

```markdown
- [ ] M1-03 Chuyển tiền giữa hai tài khoản
  - Phụ thuộc: M1-01
  - Tiêu chí: <điều người dùng làm được và kết quả nhìn thấy>
  - Spec: <đường dẫn, nếu có>
```

Trạng thái: `[ ]` chưa làm, `[~]` đang làm, `[x]` xong, `[!]` bị chặn (kèm lý do). Agent chỉ đổi trạng thái và thêm đường dẫn spec; đổi tiêu chí hay phạm vi cần PO yêu cầu.

### `docs/checklist.md` mặc định
- Đạt mọi tiêu chí của mục, đã kiểm end-to-end như người dùng.
- Logic mới có test; toàn bộ test qua.
- Màn hình có trạng thái trống, đang tải, lỗi; trạng thái trống nói rõ bước tiếp theo.
- Tính năng phức tạp có hướng dẫn lần đầu: bỏ qua được, hiện một lần, mở lại được, dùng chung một component. Phức tạp là nhiều bước, có thao tác không hiển nhiên hoặc khó hoàn tác.
- Đạt WCAG 2.2 AA.
- Input từ ngoài được kiểm tra; secret không nằm trong repo.

## Khởi tạo (`/devsetup:product-init`)
1. PO mô tả sản phẩm. Agent đọc repo nếu đã có code.
2. Hỏi mức độ: prototype, nội bộ hay production.
3. Hỏi theo vòng, mỗi vòng tối đa 3 câu, single hoặc multiple choice, có "Other" và "Chưa biết, đề xuất giúp". Dùng `AskUserQuestion`; không có thì đánh số bằng text. Lưu câu trả lời sau mỗi vòng.
4. Hỏi trước những gì sẽ làm agent phải dừng về sau.
5. Đề xuất stack và chia MVP, tóm tắt, PO sửa và duyệt.
6. Sinh bộ file.

### Câu hỏi
Câu lõi (đề xuất, ghép từ Jobs-to-be-Done, Working Backwards, Shape Up, arc42):

1. Ai dùng, trong tình huống nào?
2. Hiện họ làm việc đó bằng cách nào, khó ở đâu?
3. Vì sao họ chọn sản phẩm này thay vì cách hiện tại?
4. Những tính năng nào thiếu thì sản phẩm vô dụng, cái gì để sau, cái gì không làm?
5. Dùng trên web, iOS hay Android; có hệ thống sẵn có nào phải dùng chung không?
6. Có dữ liệu nhạy cảm hoặc yêu cầu pháp lý nào không?

Hỏi trước để không phải dừng:

7. Đăng nhập bằng cách nào, có những vai trò nào?
8. Có dịch vụ ngoài nào (thanh toán, email, SMS, bản đồ); đã có tài khoản và key chưa? Chưa có thì làm bằng dữ liệu giả được không?
9. Ngân sách cho dịch vụ trả phí và nơi sẽ deploy?
10. Đã có brand (logo, màu, giọng văn) và dữ liệu mẫu chưa?

| Loại sản phẩm | Hỏi thêm |
|---|---|
| Website, landing page | Hành động chính của khách, nguồn nội dung, SEO |
| Web app, admin | Quyền của từng vai trò, flow chính, dữ liệu chính |
| Mobile | Dùng khi mất mạng, camera, vị trí, thông báo |
| API, backend | Hệ thống nào gọi, xác thực, lượng dùng dự kiến |
| CLI, library | Ai gọi, tương thích bản cũ, cách phát hành |
| AI agent, MCP | Việc agent làm, việc cần người duyệt, cách đánh giá |

Key và secret không được dán vào chat hay ghi vào file; agent hướng dẫn PO đặt vào secret của environment.

## Tự phát triển (`/devsetup:build`)
1. Đọc `PRODUCT.md`, roadmap, checklist, architecture, decisions và `git log`. Chạy app và test để chắc trạng thái hiện tại không hỏng.
2. Lấy mục `[~]`, hoặc mục `[ ]` đầu tiên đã đủ phụ thuộc trong MVP hiện tại.
3. Mục lớn hoặc mơ hồ (nhiều màn hình, có tiền, phân quyền, dữ liệu nhạy cảm, hoặc nhiều cách hiểu) thì tự viết spec trong `docs/superpowers/specs/`. Chỉ hỏi khi các cách hiểu cho ra sản phẩm khác nhau.
4. Làm theo TDD, đối chiếu checklist, commit, đánh dấu `[x]`, review theo rule rồi push lên nhánh `mvp-<n>`.
5. Lặp lại, không dừng giữa các giai đoạn.
6. Hết mục làm được: review toàn MVP, tạo PR kèm screenshot, việc đã làm, mục bị chặn, quyết định tự chọn, cách dùng thử. Dừng chờ PO merge.

**Chỉ hỏi khi:** tốn tiền, thiếu tài khoản hoặc key mà dữ liệu giả không thay được, pháp lý, deploy, xoá dữ liệu, đổi phạm vi. Việc khác tự quyết và ghi vào `decisions.md`. Mục bị chặn thì đánh `[!]` và làm mục khác.

Câu nào đã phải hỏi mà lẽ ra hỏi được khi khởi tạo thì ghi rõ trong `decisions.md`, để bổ sung vào `questions.md`.

### Ngoại lệ rule khi đang chạy `/devsetup:build`
- Được tự gọi skill TDD, systematic-debugging, verification-before-completion, review và skill giao diện.
- Không dùng brainstorming, writing-plans, finishing-a-development-branch: các skill này dừng chờ duyệt.
- Được push lên `mvp-<n>` sau khi review và tạo PR khi bàn giao, không hỏi.
- Không chờ duyệt screenshot khung giao diện; component tự viết thì ghi lý do vào `decisions.md`.
- Giữ nguyên cổng review và lệnh cấm deploy, restart, migrate, xoá dữ liệu.

## Đổi tên plugin `kit` thành `devsetup`
- Lệnh skill lấy tên trong `plugin.json`, nên đổi thành `devsetup`; thư mục `plugins/kit` giữ nguyên. `kit-ui` giữ tên vì không có lệnh cho PO.
- `marketplace.json` có entry `devsetup` và một entry alias `kit` cùng source. Repo đã cài còn ghi `kit@devsetup` vẫn cài được, nên không mất cổng chặn push.
- Không dùng map `renames`: thử trên CLI 2.1.358, `claude plugin install` tên cũ vẫn lỗi `not found`, mà hook cloud cài bằng lệnh này. Cùng phép thử, entry alias cài được và skill mang prefix `devsetup:`.
- `install.py` đổi `kit@devsetup` và `kit@dev-kit` thành `devsetup@devsetup`, giữ lựa chọn bật/tắt, và không bật alias.
- Gỡ alias khi mọi repo đã chạy lại `install.py`.

## Thay đổi trong devsetup
- Skill `product-init` (`SKILL.md`, `questions.md`) và skill `build`.
- `plugins/kit/rules.md`, `plugins/kit-ui/rules-ui.md`: thêm ngoại lệ trên.
- Prompt cài trong `docs/install.md`: nhận mô tả sản phẩm, đọc `product-init/SKILL.md` từ bản clone, cài plugin, rồi dừng.
- `README.md`, `docs/usage.md`.

## Kiểm thử
- `python3 tests/test_product_init.py`, `tests/test_install.py`, `tests/test_review_gate.py`.
- Cài thử `kit@devsetup` và `devsetup@devsetup` từ marketplace local trong `HOME` riêng.
- Chạy thử khởi tạo trên repo trống và repo cũ; chạy thử `build` với roadmap nhỏ.

## Giới hạn
- Một session khó làm hết MVP lớn; PO có thể phải gõ `/devsetup:build` lại. Tiến độ nằm trong roadmap và git.
- Sai từ đầu có thể lan cả MVP, vì vậy MVP 1 phải nhỏ.
- Checklist và ngoại lệ là chỉ dẫn, không phải cơ chế cưỡng chế.
