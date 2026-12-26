# Cập nhật, gỡ, phát triển

Về [README](../README.md).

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

### Đang dùng plugin tên `kit`

Plugin `kit` đã đổi thành `devsetup`. Chạy lại `install.py` trên từng repo rồi commit. Repo chưa chạy vẫn cài
được nhờ entry `kit` trong marketplace. Entry này sẽ gỡ khi mọi repo đã chuyển.

Máy local đã cài `kit` thì cài thêm tên mới, nếu không cổng chặn push có thể tắt:

```bash
claude plugin marketplace update devsetup
```

```bash
claude plugin install devsetup@devsetup --scope project
```

## Phát triển kit

```bash
python3 tests/test_review_gate.py
```

```bash
python3 tests/test_install.py
```

```bash
python3 tests/test_product_init.py
```

Nâng phiên bản plugin: xem diff upstream, sửa `sha` trong `.claude-plugin/marketplace.json`, commit.
