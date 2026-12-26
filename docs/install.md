# Cài đặt

Về [README](../README.md).

## Chọn profile

| Sản phẩm | Lệnh cài | Có thêm |
|---|---|---|
| Backend, service, MCP, không có giao diện | `install.py <project>` | |
| Có giao diện | `install.py <project> --ui web,ios,android` (chỉ ghi platform cần) | `devsetup-ui`, impeccable, emil, information-architecture, ux-research-skills, ux-writing, ui-ux-pro-max, playwright |

- `web` gồm website, landing page và admin.
- Chạy lại với platform khác thì cộng thêm. Bỏ profile: tắt các plugin trên và xoá `DEVSETUP_UI` trong `.claude/settings.json`.
- Profile giao diện chỉ có ở [Cách A](#cách-a-đủ-plugin-cho-một-project). Bộ plugin này thêm khoảng 8k token vào mỗi session.
- `playwright` thuộc profile giao diện. Project cài từ trước vẫn giữ.

Design system: shadcn/ui (web), SwiftUI theo Apple HIG (iOS), Jetpack Compose với Material 3 (Android).
Quy tắc: [`plugins/devsetup-ui/`](../plugins/devsetup-ui). Rules iOS và Android chưa được kiểm chứng trên app thật.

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

## Repo đã có cấu hình

Không chép đè: `.claude/settings.json` có sẵn sẽ mất. Dùng [prompt cài](#nhờ-ai-agent-cài-cách-a-hoặc-b) hoặc
`install.py` để gộp.

| Repo đang có | Cách làm |
|---|---|
| Chưa có `.claude/settings.json` | [Cài tay](../README.md#cài-tay), từ bước 2 |
| `settings.json`, hook hoặc plugin riêng | Chạy installer, xem các dòng `Đổi`, `CẢNH BÁO` trước khi merge. Đã có `.claude/hooks/session-start.sh` không phải bản devsetup từng phát hành thì installer dừng, không ghi gì |
| Bản chép thẳng (`.claude/rules/devsetup.md`) | Chạy installer với `--cloud` (Cách B) |
| `.gitignore` bỏ qua `.claude/` | Sửa để hai file trên được commit |

Nhánh tạo trước khi merge chưa có hai file này: merge nhánh mặc định vào trước khi làm tiếp.

## Điều kiện trên cloud

- Session chỉ gắn **một** repo. Session nhiều repo hoặc thread trong Claude Project không chạy hook của repo
  ([tài liệu](https://code.claude.com/docs/en/settings#settings-in-cloud-sessions)).
- Network access của environment không được là `None`.
- Session đang chạy prompt cài chưa có plugin và cổng chặn.

## Cách A: đủ plugin cho một project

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

1. Xem lại các dòng `Đổi`, `CẢNH BÁO` mà installer in ra.
2. Commit thư mục `.claude/` của project.
3. Mở phiên Claude Code tại project, đồng ý tin cậy thư mục, cài plugin khi được hỏi.

Nếu không được hỏi:

```bash
claude plugin marketplace add tuongbeo/devsetup
```

```bash
claude plugin install devsetup@devsetup --scope project
```

Lặp lại lệnh `install` cho các plugin còn lại đang bật trong `enabledPlugins`.

Trên cloud (claude.ai/code), hook `.claude/hooks/session-start.sh` tự cài mọi plugin đang bật khi mở session.

Installer giữ nguyên các mục khác trong `.claude/settings.json`. Nó đặt `false` cho bản cùng tên từ marketplace
gốc để hook không chạy hai lần. Nếu bạn dùng fork hoặc bản local của devsetup, truyền `--repo owner/tên` hoặc
`--path /đường/dẫn/devsetup`.

## Cách B: bản gọn cho một repo

```bash
python3 devsetup/install.py /đường/dẫn/project --cloud
```

Commit thư mục `.claude/`. Installer chép `rules/devsetup.md`, `hooks/review-gate.py` và thêm hook vào
`settings.json`. Quy tắc gồm cả ponytail và caveman rút gọn.

## Cách C: bản gọn cho mọi repo trên cloud

Dán nội dung [`setup-cloud.sh`](../setup-cloud.sh) vào ô *Setup script* của cloud environment.
Network access phải cho phép `raw.githubusercontent.com` (mức mặc định có sẵn).

Cloud lưu lại máy đã setup. Muốn cài lại ngay (tải lỗi, devsetup mới) thì sửa script một chút và lưu.

## Nhờ AI agent cài (Cách A hoặc B)

Mở agent tại repo cần cài rồi dán:

```text
Cài bộ plugin/skill chuẩn từ https://github.com/tuongbeo/devsetup vào repo hiện tại và lập hồ sơ sản phẩm. Tự làm các bước; chỉ dừng để hỏi tôi ở bước phỏng vấn sản phẩm, hoặc khi có lỗi hay xung đột. Thông tin nào cần ở tôi (kể cả mô tả sản phẩm) thì hỏi, không đoán.

1. Kiểm tra: đang ở gốc git repo có ít nhất một commit; có git, python3, node (không phải cloud thì thêm claude). Thiếu thì chỉ cách xử lý và dừng.
2. Nếu đã có .claude/settings.json hoặc .claude/hooks/, đọc trước và ghi lại hiện trạng. Không xoá mục, hook hay plugin có sẵn. Đã có marketplace devsetup trỏ nguồn khác tuongbeo/devsetup thì báo tôi nguồn đó và hỏi giữ hay đổi; giữ thì truyền --repo hoặc --path tương ứng. Đã đủ sáu file hồ sơ (xem cả trên origin/develop) thì không phỏng vấn lại.
3. Chạy `git fetch --prune origin`. Tạo nhánh chore/claude-devsetup từ origin/develop nếu có, không thì từ nhánh mặc định; PR vào chính nhánh gốc đó. Nhánh đã tồn tại thì hỏi tôi dùng tiếp hay đặt tên khác. Session chỉ cho push một nhánh chỉ định thì dùng nhánh đó.
4. Clone vào thư mục tạm NGOÀI repo (đã clone rồi thì dùng lại, gán d vào thư mục cha của nó):
   d=$(mktemp -d)
   git clone --depth 1 https://github.com/tuongbeo/devsetup "$d/devsetup"
   Đọc $d/devsetup/plugins/devsetup/skills/product-init/SKILL.md và làm theo đúng file đó (phiên này chưa nạp plugin nên không gọi bằng lệnh).
   Sau khi tôi duyệt hồ sơ, chạy installer, thêm --ui kèm danh sách platform (web, ios, android) nếu sản phẩm có giao diện; chưa rõ platform thì hỏi tôi:
   python3 "$d/devsetup/install.py" "$PWD"
   Installer báo "bản chép thẳng" thì chạy lại với --cloud và bỏ --ui (bản chép thẳng không có profile giao diện). Liệt kê lại cho tôi mọi dòng "Đổi", "CẢNH BÁO". Installer báo session-start.sh không phải bản của devsetup thì cho tôi xem khác biệt và hỏi, không tự xoá.
5. Kiểm tra (bản --cloud: thay hai mục đầu bằng việc có đủ .claude/settings.json với hook PreToolUse, .claude/hooks/review-gate.py, .claude/rules/devsetup.md, rồi bỏ qua bước 6):
   - .claude/settings.json là JSON hợp lệ, có marketplace devsetup và hook SessionStart.
   - .claude/hooks/session-start.sh tồn tại và qua được `bash -n`.
   - `git check-ignore .claude/settings.json .claude/hooks/session-start.sh .claude/rules/project.md PRODUCT.md docs/roadmap.md docs/checklist.md docs/architecture.md docs/decisions.md` không in gì. Nếu có in, sửa .gitignore vừa đủ để các file đó được commit.
6. Nếu KHÔNG phải cloud session (CLAUDE_CODE_REMOTE khác "true"), cài plugin ngay:
   claude plugin marketplace add "$(python3 -c 'import json;s=json.load(open(".claude/settings.json"))["extraKnownMarketplaces"]["devsetup"]["source"];print(s.get("repo") or s["path"])')"
   claude plugin marketplace update devsetup
   claude plugin marketplace list   # không thấy devsetup thì dừng và báo
   python3 -c 'import json;[print(p) for p,on in json.load(open(".claude/settings.json"))["enabledPlugins"].items() if on and p.endswith("@devsetup")]' | while read -r p; do claude plugin install "$p" --scope project </dev/null && claude plugin update "$p" --scope project </dev/null || echo "LỖI: $p"; done
   claude plugin list
   Plugin đang bật từ nguồn khác: liệt kê, không tự cài.
   Nếu là cloud session thì bỏ qua: hook sẽ tự cài khi mở session mới.
7. Chỉ `git add` đúng các file installer đã ghi (và .gitignore nếu đã sửa) cùng các file hồ sơ: PRODUCT.md, docs/roadmap.md, docs/checklist.md, docs/architecture.md, docs/decisions.md, .claude/rules/project.md. Không add cả thư mục .claude/ hay settings.local.json. Tôi đồng ý cho push nhánh này và tạo draft PR. Không merge, không push vào nhánh mặc định. Không push hoặc không tạo được PR: giữ commit, báo lỗi và đưa lệnh hoặc link để tôi tự làm.
8. Báo cáo: file đã thay đổi, plugin cài lỗi, link PR. Hướng dẫn tôi từng bước để merge PR, (máy local: pull nhánh đã merge,) mở session mới và gõ /devsetup:build (bản --cloud không có lệnh này, nói rõ). Rồi dừng, không viết code ứng dụng.
```

Sau đó merge PR và mở session mới để plugin được nạp.
