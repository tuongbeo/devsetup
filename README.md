# devsetup

Bộ cài Claude Code dùng chung cho nhiều project, gồm ba phần:

- **Quy tắc làm việc:** review theo độ lớn diff, làm trên nhánh riêng, không tự deploy hay xoá dữ liệu.
- **Cổng chặn push:** Claude không `git push` hoặc `gh pr create` được nếu commit chưa được đánh dấu đã review.
- **Plugin:** superpowers, ponytail, caveman, Trail of Bits, code-review, pr-review-toolkit,
  claude-mem. Bộ thiết kế giao diện cài thêm theo [profile](#chọn-profile). Plugin bên thứ ba được ghim theo commit đã xem (manifest và hook), không chép mã vào repo này.

## Chọn profile

| Sản phẩm | Lệnh cài | Có thêm |
|---|---|---|
| Backend, service, MCP, không có giao diện | `install.py <project>` | |
| Có giao diện | `install.py <project> --ui web,ios,android` (chỉ ghi platform cần) | `kit-ui`, impeccable, emil, information-architecture, ux-research-skills, ux-writing, ui-ux-pro-max, playwright |

- `web` gồm website, landing page và admin.
- Chạy lại với platform khác thì cộng thêm. Bỏ profile: tắt các plugin trên và xoá `DEVSETUP_UI` trong `.claude/settings.json`.
- Profile giao diện chỉ có ở [Cách A](#cách-a-đủ-plugin-cho-một-project). Bộ plugin này thêm khoảng 8k token vào mỗi session.
- `playwright` thuộc profile giao diện. Project cài từ trước vẫn giữ.

### Quy trình khi có giao diện

1. **Khung:** research, sitemap, `impeccable`, dựng 3-5 trang và styleguide, bạn duyệt screenshot.
2. **Từng feature:** phân cỡ S, M, L; cổng kiểm tăng theo cỡ.
3. **Trước release:** `impeccable` critique và audit toàn app. Không có bước test với người thật.

Design system: shadcn/ui (web), SwiftUI theo Apple HIG (iOS), Jetpack Compose với Material 3 (Android).
Chi tiết: [`plugins/kit-ui/`](plugins/kit-ui). Rules iOS và Android chưa được kiểm chứng trên app thật.

Cần thêm trong từng project web: shadcn/ui ([skill](https://ui.shadcn.com/docs/skills) và
[MCP](https://ui.shadcn.com/docs/mcp)), axe, ESLint. iOS cần Mac có Xcode.

## Chọn cách cài

| Bạn cần | Cách cài | Có gì |
|---|---|---|
| Đủ plugin cho một project (máy local và cloud) | [Cách A](#cách-a-đủ-plugin-cho-một-project) | Quy tắc, cổng chặn, mọi plugin |
| Bản gọn cho một repo, không cần marketplace | [Cách B](#cách-b-bản-gọn-cho-một-repo) | Quy tắc, cổng chặn |
| Bản gọn cho mọi repo trên cloud | [Cách C](#cách-c-bản-gọn-cho-mọi-repo-trên-cloud) | Quy tắc, cổng chặn |

Chỉ chọn **một** cách cho mỗi repo. Dùng chồng Cách C với A hoặc B thì quy tắc và cổng chặn bị cài hai lần.

## Yêu cầu

- `git`, `python3`.
- Cách A cần thêm `claude` CLI và `node` (hook của ponytail, caveman và playwright).
- `semgrep` nếu dùng `static-analysis:semgrep`.

## Cài đặt

### Theo loại repo

Các bước dưới đây dùng Cách A, chạy được từ cloud session (kể cả app Claude trên điện thoại).

#### Repo mới

1. Tạo repo trên GitHub, chọn **Add a README** để có sẵn nhánh mặc định.
2. Cài bằng một trong hai cách:
   - Mở session tại repo đó và dán [prompt cài](#nhờ-ai-agent-cài-cách-a-hoặc-b).
   - Chép tay `.claude/settings.json` và `.claude/hooks/session-start.sh` từ repo này, giữ nguyên đường dẫn.
     Hai file này giống hệt kết quả installer trên repo chưa có `.claude/`.
3. Đưa thay đổi vào nhánh mặc định (merge PR).
4. Mở session **mới** và [kiểm tra](#kiểm-tra-đã-cài-xong).

#### Repo cũ

Không chép đè: `.claude/settings.json` có sẵn sẽ mất. Dùng [prompt cài](#nhờ-ai-agent-cài-cách-a-hoặc-b) hoặc
`install.py` để gộp.

| Repo đang có | Cách làm |
|---|---|
| Chưa có `.claude/settings.json` | Như repo mới, từ bước 2 |
| `settings.json`, hook hoặc plugin riêng | Chạy installer, xem các dòng `Đổi`, `Bỏ`, `CẢNH BÁO` trước khi merge |
| Bản chép thẳng (`.claude/rules/devsetup.md`) | Chạy installer với `--cloud` (Cách B) |
| Bản tên `dev-kit` | Theo [mục riêng](#đang-dùng-bản-tên-dev-kit) |
| `.gitignore` bỏ qua `.claude/` | Sửa để hai file trên được commit |

Nhánh tạo trước khi merge chưa có hai file này: merge nhánh mặc định vào trước khi làm tiếp.

#### Điều kiện trên cloud

- Session chỉ gắn **một** repo. Session nhiều repo hoặc thread trong Claude Project không chạy hook của repo
  ([tài liệu](https://code.claude.com/docs/en/settings#settings-in-cloud-sessions)).
- Network access của environment không được là `None`.
- Session đang chạy prompt cài chưa có plugin và cổng chặn.

### Cách A: đủ plugin cho một project

```bash
git clone https://github.com/tuongbeo/devsetup
```

```bash
python3 devsetup/install.py /đường/dẫn/project
```

Sản phẩm có giao diện thì thêm `--ui`:

```bash
python3 devsetup/install.py /đường/dẫn/project --ui web
```

1. Xem lại các dòng `Đổi`, `Bỏ`, `CẢNH BÁO` mà installer in ra.
2. Commit thư mục `.claude/` của project.
3. Mở phiên Claude Code tại project, đồng ý tin cậy thư mục, cài plugin khi được hỏi.

Nếu không được hỏi:

```bash
claude plugin marketplace add tuongbeo/devsetup
```

```bash
claude plugin install kit@devsetup --scope project
```

Lặp lại lệnh `install` cho các plugin còn lại đang bật trong `enabledPlugins`.

Trên cloud (claude.ai/code), hook `.claude/hooks/session-start.sh` tự cài mọi plugin đang bật khi mở session.

Installer giữ nguyên các mục khác trong `.claude/settings.json`. Nó đặt `false` cho bản cùng tên từ marketplace
gốc để hook không chạy hai lần. Nếu bạn dùng fork hoặc bản local của kit, truyền `--repo owner/tên` hoặc
`--path /đường/dẫn/kit`.

### Cách B: bản gọn cho một repo

```bash
python3 devsetup/install.py /đường/dẫn/project --cloud
```

Commit thư mục `.claude/`. Installer chép `rules/devsetup.md`, `hooks/review-gate.py` và thêm hook vào
`settings.json`. Quy tắc gồm cả ponytail và caveman rút gọn.

### Cách C: bản gọn cho mọi repo trên cloud

Dán nội dung [`setup-cloud.sh`](setup-cloud.sh) vào ô *Setup script* của cloud environment.
Network access phải cho phép `raw.githubusercontent.com` (mức mặc định có sẵn).

Cloud lưu lại máy đã setup. Muốn cài lại ngay (tải lỗi, kit mới) thì sửa script một chút và lưu.

### Nhờ AI agent cài (Cách A hoặc B)

Mở agent tại repo cần cài rồi dán:

```text
Cài bộ plugin/skill chuẩn từ https://github.com/tuongbeo/devsetup vào repo hiện tại. Tự làm hết các bước, chỉ dừng khi có lỗi hoặc xung đột.

1. Kiểm tra: đang ở gốc git repo; có git, python3, node. Thiếu thì báo và dừng. Hỏi tôi sản phẩm có giao diện không, trên platform nào (web, ios, android). Có thì thêm --ui <platform> vào lệnh installer ở bước 4; không thì bỏ qua.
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

### Kiểm tra đã cài xong

- Mở session mới, tạo một commit trên **nhánh thử** rồi yêu cầu Claude push mà không review: lệnh phải bị từ chối.
  Nếu cổng chặn chưa cài, nhánh thử sẽ lên remote thật; khi đó xoá nhánh và cài lại.
- Cách A: `claude plugin list` phải có `kit@devsetup`. Trên cloud, hook in `devsetup: đã cài đủ plugin`.

## Sử dụng hiệu quả

### Gọi skill (cần plugin superpowers)

Claude **không tự** bắt đầu skill superpowers, bạn phải gõ lệnh. Các skill sau tự nối tiếp.

| Việc | Gõ |
|---|---|
| Feature mới | `/superpowers:brainstorming` |
| Bugfix | `/superpowers:systematic-debugging` |
| Hotfix | Không cần skill: nói rõ là hotfix. Claude sửa nhỏ nhất, kèm test tái hiện, chờ bạn đồng ý mới deploy |

Skill review bên dưới Claude được tự chạy. Skill khác của Trail of Bits và plugin: Claude đề xuất rồi chờ bạn, trừ các skill giao diện trong profile `--ui`.

Với Cách B, C: thêm plugin tại https://claude.ai/customize/plugins. Skill nào chưa cài thì Claude dùng
`code-review` có sẵn và ghi rõ đã bỏ qua gì.

### Review trước khi push

| Thay đổi | Claude chạy |
|---|---|
| Chỉ tài liệu | Đọc lại diff |
| Dưới 50 dòng code, không nhạy cảm | `ponytail:ponytail-review`, `code-review` |
| Từ 50 dòng, hoặc nhạy cảm | Thêm `/pr-review-toolkit:review-pr` |
| Sắp tạo hoặc cập nhật PR (trừ diff chỉ tài liệu) | Thêm `differential-review`, `/insecure-defaults:audit` |
| Thiết kế API hoặc cấu hình mới | Thêm `sharp-edges` |
| Đổi dependency | Thêm `supply-chain-risk-auditor` |

*Nhạy cảm:* auth, session, secret, phân quyền, input từ ngoài, SQL, deploy, CI.
Bản đầy đủ: [`plugins/kit/rules.md`](plugins/kit/rules.md).

Review xong, Claude đánh dấu `HEAD` bằng `review-gate.py mark` rồi mới push. Commit thêm thì phải đánh dấu lại.

### Khi bị cổng chặn từ chối

| Thông báo | Cách xử lý |
|---|---|
| `... chưa được review` | Cho Claude review, rồi chạy lệnh `mark` ghi trong thông báo. `mark` yêu cầu không còn thay đổi chưa commit |
| `Chạy lệnh push thành một lệnh riêng` | Không ghép push với commit, test hay `$(...)`. Dùng `git -C <đường dẫn> push ...` |
| `Cổng chặn không cho ...` | Push ép, xoá nhánh, `--all`, `--tags` bị cấm. Cần thật thì bạn tự gõ lệnh |

### Chỉnh mức trả lời và viết code (Cách A)

- ponytail: `/ponytail lite|full|ultra`, tắt bằng `stop ponytail`.
- caveman: `/caveman`, tắt bằng `stop caveman`.
- Mặc định của project nằm ở `env` trong `.claude/settings.json`.

## Cập nhật và gỡ

| Việc | Cách làm |
|---|---|
| Cập nhật plugin (Cách A, máy local) | `claude plugin marketplace update devsetup`, rồi `claude plugin update <tên>@devsetup` |
| Lấy kit mới (Cách A, B) | `git pull` trong thư mục devsetup, chạy lại `install.py` như lúc cài, commit |
| Lấy kit mới (Cách C) | Sửa nhẹ Setup script và lưu |
| Gỡ Cách A | Trong `.claude/settings.json` bỏ các mục `devsetup`, hook `SessionStart` và các dòng `false` installer đã thêm; xoá `.claude/hooks/session-start.sh` |
| Gỡ Cách B | Bỏ hook `PreToolUse` trong `.claude/settings.json`, xoá `.claude/rules/devsetup.md` và `.claude/hooks/review-gate.py` |
| Gỡ Cách C | Xoá nội dung Setup script |

### Đang dùng bản tên `dev-kit`

Làm đúng thứ tự:

1. Chạy lại `install.py` trên **từng** repo rồi commit (repo dùng Cách B thì thêm `--cloud`). Repo dùng Cách A
   chưa chạy thì cloud session mới sẽ cài lỗi và mất cổng chặn push.
2. Máy local, sau khi mọi repo đã chuyển: `claude plugin marketplace remove dev-kit`, rồi `add` lại và cài.
   Lệnh `remove` xoá luôn các mục `dev-kit` trong settings của project đang đứng, nên không chạy trước bước 1.

## Giới hạn

- Cổng chặn là lời nhắc, **không phải ranh giới bảo mật**. Nó chỉ xem lệnh Claude chạy qua Bash, **không chặn**
  tool MCP của GitHub, `gh api`, script chứa lệnh push, git alias, hay lệnh bạn tự gõ.
- Kit `devsetup` (quy tắc, cổng chặn) và `setup-cloud.sh` lấy từ nhánh mặc định, không ghim theo commit.
  Ai sửa được repo này thì sửa được hook chạy trên máy bạn.
- `playwright` chạy `npx @playwright/mcp@latest`, phần này cũng không được ghim.
- `impeccable` tải một engine dạng binary từ GitHub releases, rồi hook chạy nó sau mỗi lần sửa file. Bản tải
  được đối chiếu checksum trong commit đã ghim, nhưng nội dung binary chưa được xem. Launcher cũng chạy
  `~/.impeccable/bin/impeccable` hoặc `impeccable` trên PATH mà không kiểm hash; đặt `IMPECCABLE_BIN` nếu cần
  chỉ định bản tin cậy.
- `claude-mem` lưu dữ liệu trong container, nên mất khi container cloud bị thu hồi. Ở session mới, hook khởi động
  của nó có thể báo lỗi ENOENT một lần.
- Ledger của ponytail mặc định bật (ghi CSV tại máy). Tắt bằng `/plugin configure ponytail@devsetup`.

## Phát triển kit

```bash
python3 tests/test_review_gate.py
```

```bash
python3 tests/test_install.py
```

Nâng phiên bản plugin: xem diff upstream, sửa `sha` trong `.claude-plugin/marketplace.json`, commit.

## License

Xem [`LICENSE`](LICENSE).
