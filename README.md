# devsetup

Bộ cài Claude Code dùng chung cho nhiều project. Dán một prompt, AI agent cài vào repo; mỗi session sau tự nạp
quy tắc, cổng chặn push và bộ plugin.

## Bắt đầu

Mở Claude Code (terminal, hoặc [claude.ai/code](https://claude.ai/code), kể cả trên điện thoại) và dán prompt sau.
Sửa hai dòng đầu theo ý bạn:

```text
Repo cần cài: repo hiện tại (hoặc: repo mới tên <tên>)
Sản phẩm tôi muốn làm: <mô tả bằng lời của bạn; để trống thì agent hỏi>

Cài devsetup từ https://github.com/tuongbeo/devsetup vào repo trên.
Nếu là repo mới: tạo repo private có sẵn README trên GitHub rồi làm việc trong đó. Không tạo được thì hướng dẫn tôi tạo.
Sau đó clone devsetup ra thư mục tạm ngoài repo, đọc docs/install.md, mục "Nhờ AI agent cài (Cách A hoặc B)",
và làm đúng theo prompt ở đó.
Tôi đồng ý push nhánh cài đặt và tạo draft PR; không merge, không push thẳng vào nhánh mặc định.
Cài xong thì báo tôi: đã đổi gì, lỗi gì, link PR và bước tiếp theo.
```

Agent tự làm: kiểm tra máy, phỏng vấn bạn về sản phẩm, sinh hồ sơ (`PRODUCT.md`, roadmap, checklist,
architecture, decisions), chạy installer, tạo draft PR và báo khi xong.

Việc bạn phải tự làm:

1. Trả lời câu hỏi phỏng vấn và duyệt hồ sơ.
2. Merge PR.
3. Mở session **mới** (plugin chỉ nạp khi session khởi động).
4. Gõ `/devsetup:build` để làm MVP đầu tiên. Muốn đưa tới người dùng thì gõ `/devsetup:release`.

Bước 4 chỉ có ở bản đủ plugin (Cách A). Trước khi cài trên cloud, xem
[điều kiện](docs/install.md#điều-kiện-trên-cloud). Xem thêm [sử dụng](docs/usage.md).

### Cài tay

1. Repo mới: tạo trên GitHub, chọn **Add a README**.
2. Chép `.claude/settings.json` và `.claude/hooks/session-start.sh` từ repo này, giữ nguyên đường dẫn.
   Hai file này giống hệt kết quả installer trên repo chưa có `.claude/`.
3. Merge vào nhánh mặc định, mở session mới.

Repo đã có cấu hình thì **không chép đè**, xem [repo đã có cấu hình](docs/install.md#repo-đã-có-cấu-hình).
Sản phẩm có giao diện cần thêm `--ui`, xem [chọn profile](docs/install.md#chọn-profile).

## Dev setup là gì?

Không phải một agent mới. devsetup là **lớp đóng gói và điều phối** cho Claude Code, gồm:

- **Installer** (`install.py`): ghi cấu hình vào repo, giữ nguyên mục có sẵn.
- **Marketplace** riêng: plugin bên thứ ba được ghim theo commit, không chép mã vào repo này.
- **Plugin `devsetup@devsetup`:** quy tắc làm việc, cổng chặn push, ba lệnh `product-init`, `build`, `release`.

## Người dùng là ai, cần gì, được gì?

| Người dùng | Cần | devsetup đáp ứng |
|---|---|---|
| PO, founder, người không chuyên code | Biến ý tưởng thành sản phẩm mà không phải hiểu công cụ | Phỏng vấn bằng ngôn ngữ nghiệp vụ, build theo từng MVP, bạn nghiệm thu |
| Dev làm một mình hoặc nhóm nhỏ | Code do agent viết vẫn được review và test | TDD, review theo độ lớn diff, chặn push khi chưa review |
| Người có nhiều repo | Cấu hình giống nhau, không cài lại | Cấu hình nằm trong repo, session cloud tự cài plugin |

Giá trị chung: một lần cài thay cho việc tự chọn, cài và hoà giải nhiều plugin; quy tắc yêu cầu Claude không
tự deploy hay xoá dữ liệu khi chưa được đồng ý.

## So với cài plugin riêng lẻ

devsetup không cạnh tranh với các plugin bên dưới, nó dùng chính chúng. Khác biệt nằm ở phần ghép:

| Vấn đề khi tự cài | devsetup làm | Vì sao có ích |
|---|---|---|
| Phải tự tìm, cài từng plugin; container cloud mới không có plugin nào | Cài một lần, hook tự cài lại | Không sót plugin |
| Chỉ dẫn các plugin chồng nhau (superpowers muốn luôn gọi skill; ponytail và TDD lệch nhau về test) | [Quy tắc](plugins/devsetup/rules.md) định thứ tự ưu tiên | Hành vi dễ đoán hơn |
| Có công cụ review nhưng agent có thể bỏ qua | Hook chặn `git push`, `gh pr create` khi commit chưa đánh dấu review | Nhắc bằng hook, không chỉ bằng lời (xem [giới hạn](#giới-hạn)) |
| Plugin cập nhật, hook đổi mà không ai xem | Ghim plugin bên thứ ba theo commit đã xem | Giảm rủi ro supply chain |
| Từ ý tưởng tới release phải tự dẫn dắt | `product-init`, `build`, `release` | Tiến độ nằm trong roadmap, session dừng thì làm tiếp |

**Đánh đổi:** tốn token hơn (nhiều plugin, subagent cho từng task); quy tắc viết bằng tiếng Việt và theo một quy
trình cố định; bản ghim không tự lên bản mới; chưa có benchmark so devsetup với cách cài riêng lẻ. Nếu chỉ sửa
script nhỏ hoặc đã có quy trình riêng, cài từng plugin bạn cần sẽ hợp hơn.

## Plugin được dùng

Điểm mạnh dưới đây theo mô tả của tác giả từng plugin (xem link), devsetup chưa đo độc lập.

| Plugin | Điểm mạnh |
|---|---|
| [superpowers](https://github.com/obra/superpowers) | Quy trình đầy đủ: brainstorming, plan, TDD, debug có hệ thống, thay vì code ngay |
| [ponytail](https://github.com/DietrichGebert/ponytail) | Ép giải pháp nhỏ nhất chạy được, chống over-engineering |
| [caveman](https://github.com/JuliusBrussee/caveman) | Trả lời ngắn để giảm token, giữ nguyên code và lỗi |
| [claude-mem](https://github.com/thedotmack/claude-mem) | Bộ nhớ giữa các session (trên cloud mất theo container) |
| [code-review](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-review) | Nhiều agent review PR song song, lọc theo điểm tin cậy |
| [pr-review-toolkit](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/pr-review-toolkit) | Sáu agent chuyên biệt: test, error handling, type, comment, chất lượng, đơn giản hoá |
| [differential-review](https://github.com/trailofbits/skills/tree/main/plugins/differential-review) | Review bảo mật trên diff, dùng git history và blast radius |
| [static-analysis](https://github.com/trailofbits/skills/tree/main/plugins/static-analysis) | Chạy CodeQL, Semgrep, đọc SARIF |
| [insecure-defaults](https://github.com/trailofbits/skills/tree/main/plugins/insecure-defaults) | Tìm secret dự phòng, mặc định fail-open, crypto yếu |
| [sharp-edges](https://github.com/trailofbits/skills/tree/main/plugins/sharp-edges) | Tìm API, cấu hình dễ dùng sai |
| [supply-chain-risk-auditor](https://github.com/trailofbits/skills/tree/main/plugins/supply-chain-risk-auditor) | Kiểm advisory và rủi ro dependency npm, PyPI, Go |
| [variant-analysis](https://github.com/trailofbits/skills/tree/main/plugins/variant-analysis) | Tìm biến thể của một bug trên cả codebase |

Profile giao diện (`--ui`) thêm `devsetup-ui`, impeccable, emil, information-architecture, ux-research-skills,
ux-writing, ui-ux-pro-max và playwright, cho thiết kế, nội dung UX và kiểm thử trên trình duyệt. Nguồn và commit
ghim: [marketplace.json](.claude-plugin/marketplace.json).

## Cách hoạt động

Sơ đồ dưới đây là Cách A (đủ plugin). Hai cách khác: xem [cài đặt](docs/install.md#chọn-cách-cài).

### 1. Cài, làm một lần cho mỗi repo

```mermaid
flowchart TD
  A{Repo đã có .claude/settings.json?} -->|Chưa| B[Chép 2 file hoặc chạy prompt cài]
  A -->|Có| C[Chạy prompt cài để gộp]
  B --> D[Merge vào nhánh mặc định]
  C --> D
  D --> E[Mở session mới]
```

### 2. Mỗi khi mở session cloud

```mermaid
flowchart LR
  A[Mở session] --> B[Hook session-start.sh]
  B --> C[Cài plugin từ devsetup]
  C --> D[Nạp quy tắc và cổng chặn]
```

### 3. Luồng làm việc của dev

```mermaid
flowchart TD
  S{Loại việc?}
  S -->|Feature mới| F1["Gõ /superpowers:brainstorming"]
  F1 --> F2[Chốt thiết kế và plan]
  F2 --> F3[Code theo TDD]
  S -->|Bugfix| B1["Gõ /superpowers:systematic-debugging"]
  B1 --> B2[Tìm nguyên nhân gốc]
  B2 --> B3[Viết test tái hiện rồi sửa]
  S -->|Hotfix| H1[Nói rõ là hotfix]
  H1 --> H2[Sửa nhỏ nhất, kèm test tái hiện]
  F3 --> R[Review theo độ lớn diff]
  B3 --> R
  H2 --> R
  R --> P[Bạn đồng ý, Claude push và tạo PR]
  P -->|Hotfix| D[Bạn đồng ý deploy, ghi việc còn nợ]
```

Làm trên nhánh riêng. Chi tiết: [sử dụng](docs/usage.md).

### 4. Khi Claude push

```mermaid
flowchart TD
  A[Claude chạy git push] --> B{HEAD đã đánh dấu review?}
  B -->|Rồi| C[Cho push]
  B -->|Chưa| D[Chặn, yêu cầu review]
  D --> E[Review rồi mark]
  E --> A
```

## Kiểm tra đã cài xong

- Mở session mới, tạo một commit trên **nhánh thử** rồi yêu cầu Claude push mà không review: lệnh phải bị từ chối.
  Nếu cổng chặn chưa cài, nhánh thử sẽ lên remote thật; khi đó xoá nhánh và cài lại.
- Cách A: `claude plugin list` phải có `devsetup@devsetup`. Trên cloud, hook in `devsetup: đã cài đủ plugin`.

## Giới hạn

- Cổng chặn là lời nhắc, **không phải ranh giới bảo mật**. Nó chỉ xem lệnh Claude chạy qua Bash, **không chặn**
  tool MCP của GitHub, `gh api`, script chứa lệnh push, git alias, hay lệnh bạn tự gõ.
- Plugin `devsetup` (quy tắc, cổng chặn) và `setup-cloud.sh` lấy từ nhánh mặc định, không ghim theo commit.
  Ai sửa được repo này thì sửa được hook chạy trên máy bạn.
- `playwright` chạy `npx @playwright/mcp@latest`, phần này cũng không được ghim.
- `impeccable` (profile giao diện) tải một engine dạng binary từ GitHub releases, rồi hook chạy nó sau mỗi lần
  sửa file. Bản tải được đối chiếu checksum trong commit đã ghim, nhưng nội dung binary chưa được xem. Launcher
  cũng chạy `~/.impeccable/bin/impeccable` hoặc `impeccable` trên PATH mà không kiểm hash; đặt `IMPECCABLE_BIN`
  nếu cần chỉ định bản tin cậy.
- `claude-mem` lưu dữ liệu trong container, nên mất khi container cloud bị thu hồi. Ở session mới, hook khởi động
  của nó có thể báo lỗi ENOENT một lần.
- Ledger của ponytail mặc định bật (ghi CSV tại máy). Tắt bằng `/plugin configure ponytail@devsetup`.

## Tài liệu

| File | Nội dung |
|---|---|
| [docs/install.md](docs/install.md) | Cách A/B/C, yêu cầu, prompt cho AI agent |
| [docs/usage.md](docs/usage.md) | Gọi skill, review trước khi push, xử lý khi bị chặn |
| [docs/maintenance.md](docs/maintenance.md) | Cập nhật, gỡ, phát triển devsetup |

## License

Xem [`LICENSE`](LICENSE).
