# devsetup

Bộ cài Claude Code dùng chung cho các project: superpowers, ponytail, caveman, Trail of Bits,
code-review, pr-review-toolkit, context7, playwright, claude-mem, quy tắc review theo độ lớn diff và cổng chặn push.
Plugin bên thứ ba được ghim theo commit đã xem (manifest và hook), không chép mã vào repo này.

## Thêm vào một project

    git clone https://github.com/tuongbeo/devsetup
    python3 devsetup/install.py /đường/dẫn/project

Commit thư mục `.claude/` của project. Mở phiên Claude Code tại project, đồng ý tin cậy thư mục,
cài plugin khi được hỏi. Nếu không được hỏi:

    claude plugin marketplace add tuongbeo/devsetup
    claude plugin install kit@dev-kit --scope project

(lặp lại lệnh install cho các plugin còn lại trong `enabledPlugins`).

## Cloud session

`.claude/hooks/session-start.sh` chạy khi mở session (chỉ khi `CLAUDE_CODE_REMOTE=true`) và cài mọi plugin
đang bật trong `.claude/settings.json`. `install.py` chép hook này vào project đích.

## Yêu cầu

`git`, `python3`, `node` (hook của ponytail và caveman). Semgrep nếu dùng `static-analysis:semgrep`.

## Giới hạn

- Cổng chặn chỉ xem lệnh Claude chạy qua Bash. **Không chặn** tool MCP của GitHub, script chứa lệnh push,
  git alias, hay lệnh bạn tự gõ. Lệnh push phức tạp bị từ chối; chạy dạng `git -C <đường dẫn> push ...`.
- Chạy test cổng chặn: `python3 tests/test_review_gate.py`.
- Cloud session: xem mục dưới.
- `context7` cần environment cho phép host `mcp.context7.com`.
- `claude-mem` lưu dữ liệu trong container, nên mất khi container cloud bị thu hồi. Ở session mới, hook khởi động của nó có thể báo lỗi ENOENT một lần.
- `playwright` chạy `npx @playwright/mcp@latest`, phần này không được ghim theo `sha`.
- Ledger của ponytail mặc định bật (ghi CSV tại máy). Tắt bằng `/plugin configure ponytail@dev-kit`.
- Gỡ khỏi project: bỏ các mục `dev-kit` trong `.claude/settings.json`.

## Cập nhật plugin

Xem diff upstream, sửa `sha` trong `.claude-plugin/marketplace.json`, commit, rồi trên máy dùng chạy
`claude plugin marketplace update dev-kit` và `claude plugin update <tên>@dev-kit`.
