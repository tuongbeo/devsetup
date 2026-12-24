# devsetup

Bộ cài Claude Code dùng chung cho các project: superpowers, ponytail, caveman, Trail of Bits,
code-review, pr-review-toolkit, playwright, claude-mem, quy tắc review theo độ lớn diff và cổng chặn push.
Plugin bên thứ ba được ghim theo commit đã xem (manifest và hook), không chép mã vào repo này.

## Thêm vào một project

    git clone https://github.com/tuongbeo/devsetup
    python3 devsetup/install.py /đường/dẫn/project

Commit thư mục `.claude/` của project. Mở phiên Claude Code tại project, đồng ý tin cậy thư mục,
cài plugin khi được hỏi. Nếu không được hỏi:

    claude plugin marketplace add tuongbeo/devsetup
    claude plugin install kit@devsetup --scope project

(lặp lại lệnh install cho các plugin còn lại trong `enabledPlugins`).

## Prompt cho AI agent

Mở agent tại repo cần cài rồi dán:

```text
Cài bộ plugin/skill chuẩn từ https://github.com/tuongbeo/devsetup vào repo hiện tại. Tự làm hết các bước, chỉ dừng khi có lỗi hoặc xung đột.

1. Kiểm tra: đang ở gốc git repo; có git, python3, node. Thiếu thì báo và dừng.
2. Nếu đã có .claude/settings.json hoặc .claude/hooks/, đọc trước và ghi lại hiện trạng. Không xoá mục, hook hay plugin có sẵn (installer tự đổi mục "dev-kit" cũ sang "devsetup").
3. Tạo nhánh riêng từ nhánh mặc định: chore/claude-devsetup.
4. Clone vào thư mục tạm NGOÀI repo rồi chạy installer:
   d=$(mktemp -d)
   git clone --depth 1 https://github.com/tuongbeo/devsetup "$d/devsetup"
   python3 "$d/devsetup/install.py" "$PWD"
   Installer báo "bản chép thẳng" thì chạy lại với --cloud. Liệt kê lại cho tôi mọi dòng "Đổi", "Bỏ", "CẢNH BÁO".
5. Kiểm tra (bản --cloud: thay hai mục đầu bằng việc có đủ .claude/settings.json với hook PreToolUse, .claude/hooks/review-gate.py, .claude/rules/devsetup.md, rồi bỏ qua bước 6):
   - .claude/settings.json là JSON hợp lệ, có marketplace devsetup và hook SessionStart.
   - .claude/hooks/session-start.sh tồn tại và qua được `bash -n`.
   - `git check-ignore .claude/settings.json .claude/hooks/session-start.sh` không in gì. Nếu có in, sửa .gitignore vừa đủ để hai file được commit.
6. Nếu KHÔNG phải cloud session (CLAUDE_CODE_REMOTE khác "true"), cài plugin ngay:
   claude plugin marketplace list   # còn "dev-kit" thì KHÔNG tự gỡ: dừng và báo tôi
   claude plugin marketplace add tuongbeo/devsetup
   claude plugin marketplace list   # không thấy devsetup thì dừng và báo
   python3 -c 'import json;[print(p) for p,on in json.load(open(".claude/settings.json"))["enabledPlugins"].items() if on]' | while read -r p; do claude plugin install "$p" --scope project </dev/null || echo "LỖI: $p"; done
   claude plugin list
   Nếu là cloud session thì bỏ qua: hook sẽ tự cài khi mở session mới.
7. Chỉ `git add` đúng các file installer đã ghi (và .gitignore nếu đã sửa), không add cả thư mục .claude/ hay settings.local.json. Tôi đồng ý cho push nhánh này và tạo draft PR. Không merge, không push vào nhánh mặc định.
8. Báo cáo: file đã thay đổi, plugin cài lỗi, link PR, việc tôi còn phải làm.
```

Sau đó merge PR và mở session mới để plugin được nạp.

**Đang dùng bản tên `dev-kit`**, làm đúng thứ tự:

1. Chạy lại `install.py` trên **từng** repo rồi commit (repo bản `--cloud` thì thêm `--cloud`). Repo plugin chưa chạy
   thì cloud session mới sẽ cài lỗi và mất cổng chặn push.
2. Máy local, sau khi mọi repo đã chuyển: `claude plugin marketplace remove dev-kit`, rồi `add` lại và cài.
   Lệnh `remove` xoá luôn các mục `dev-kit` trong settings của project đang đứng, nên không chạy trước bước 1.

## Tự chạy trên cloud session (claude.ai/code)

Cloud không tự thêm marketplace khai báo trong repo, nên dùng các cách dưới đây:

1. **Mọi repo:** dán nội dung `setup-cloud.sh` vào ô *Setup script* của cloud environment.
   Network access cần cho phép `raw.githubusercontent.com` (mức mặc định có sẵn).
   Cloud lưu lại máy đã setup: muốn cài lại ngay (tải lỗi, kit mới) thì sửa script một chút và lưu.
2. **Một repo:** `python3 devsetup/install.py /đường/dẫn/project --cloud`, rồi commit thư mục `.claude/`.

Cả hai chỉ cài quy tắc (gồm ponytail và caveman rút gọn), cổng chặn.

Luồng làm việc: gõ `/superpowers:brainstorming` (feature) hoặc `/superpowers:systematic-debugging` (bugfix),
các skill sau tự nối tiếp. Lệnh này cần plugin `superpowers`.
Plugin review (superpowers, Trail of Bits...) thêm tại https://claude.ai/customize/plugins.

Muốn cài đủ plugin thay vì bản rút gọn: chạy `install.py` không kèm `--cloud`. Lệnh này chép
`.claude/hooks/session-start.sh`, hook chạy khi mở cloud session và cài mọi plugin đang bật trong
`.claude/settings.json`. Đừng dùng chung với `setup-cloud.sh`, vì rules và cổng chặn sẽ bị cài hai lần.

## Yêu cầu

`git`, `python3`, `node` (hook của ponytail và caveman). Semgrep nếu dùng `static-analysis:semgrep`.

## Giới hạn

- Cổng chặn chỉ xem lệnh Claude chạy qua Bash. **Không chặn** tool MCP của GitHub, script chứa lệnh push,
  git alias, hay lệnh bạn tự gõ. Push ép, xoá nhánh, `--all`/`--tags` và lệnh push phức tạp bị từ chối; chạy dạng `git -C <đường dẫn> push ...`.
- Chạy test cổng chặn: `python3 tests/test_review_gate.py` (cài đặt: `tests/test_install.py`).
- `claude-mem` lưu dữ liệu trong container, nên mất khi container cloud bị thu hồi. Ở session mới, hook khởi động của nó có thể báo lỗi ENOENT một lần.
- `playwright` chạy `npx @playwright/mcp@latest`, phần này không được ghim theo `sha`.
- Ledger của ponytail mặc định bật (ghi CSV tại máy). Tắt bằng `/plugin configure ponytail@devsetup`.
- Gỡ khỏi project: bỏ các mục `devsetup` trong `.claude/settings.json`.

## Cập nhật plugin

Xem diff upstream, sửa `sha` trong `.claude-plugin/marketplace.json`, commit, rồi trên máy dùng chạy
`claude plugin marketplace update devsetup` và `claude plugin update <tên>@devsetup`.
