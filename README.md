# devsetup

Bộ cài Claude Code dùng chung cho nhiều project. Cài một lần vào repo, mỗi session sau tự có:

- **Quy tắc làm việc:** review theo độ lớn diff, làm trên nhánh riêng, không tự deploy hay xoá dữ liệu.
- **Cổng chặn push:** Claude không `git push` hoặc `gh pr create` được nếu commit chưa được đánh dấu đã review.
- **Plugin:** superpowers, ponytail, caveman, Trail of Bits, code-review, pr-review-toolkit,
  claude-mem. Sản phẩm có giao diện cài thêm [profile giao diện](docs/install.md#chọn-profile). Plugin bên thứ ba được ghim theo commit đã xem (manifest và hook), không chép mã vào repo này.

Quy tắc và cổng chặn nằm trong plugin `devsetup@devsetup`.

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

## Cài nhanh

Chạy được từ cloud session, kể cả app Claude trên điện thoại.

**Repo mới**

1. Tạo repo trên GitHub, chọn **Add a README** để có sẵn nhánh mặc định.
2. Cài bằng một trong hai cách:
   - Mở session tại repo đó và dán [prompt cài](docs/install.md#nhờ-ai-agent-cài-cách-a-hoặc-b).
   - Chép tay `.claude/settings.json` và `.claude/hooks/session-start.sh` từ repo này, giữ nguyên đường dẫn.
     Hai file này giống hệt kết quả installer trên repo chưa có `.claude/`.
3. Đưa thay đổi vào nhánh mặc định (merge PR).
4. Mở session **mới** và [kiểm tra](#kiểm-tra-đã-cài-xong).

**Repo cũ:** không chép đè, `.claude/settings.json` có sẵn sẽ mất. Xem
[repo đã có cấu hình](docs/install.md#repo-đã-có-cấu-hình).

**Từ ý tưởng tới sản phẩm:** [prompt cài](docs/install.md#nhờ-ai-agent-cài-cách-a-hoặc-b) hỏi bạn về sản phẩm
và sinh hồ sơ. Merge PR, mở session mới, gõ `/devsetup:build`; muốn đưa tới người dùng thì gõ
`/devsetup:release`. Xem [sử dụng](docs/usage.md). Chỉ Cách A.

Sản phẩm có giao diện cần thêm `--ui`, xem [chọn profile](docs/install.md#chọn-profile).

Trước khi cài trên cloud, xem [điều kiện](docs/install.md#điều-kiện-trên-cloud).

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
