# Cập nhật, gỡ, phát triển

Về [README](../README.md).

## Cập nhật và gỡ

| Việc | Cách làm |
|---|---|
| Cập nhật plugin (Cách A, máy local) | `claude plugin marketplace update devsetup`, rồi `claude plugin update <tên>@devsetup` |
| Lấy bản devsetup mới (Cách A, B) | `git pull` trong thư mục devsetup, chạy lại `install.py` như lúc cài, commit. Installer báo `session-start.sh` khác bản devsetup: nếu bạn không tự sửa file đó thì xoá rồi chạy lại |
| Lấy bản devsetup mới (Cách C) | Sửa nhẹ Setup script và lưu |
| Gỡ Cách A | Trong `.claude/settings.json` bỏ các mục `devsetup`, hook `SessionStart` và các dòng `false` installer đã thêm; xoá `.claude/hooks/session-start.sh` |
| Gỡ Cách B | Bỏ hook `PreToolUse` trong `.claude/settings.json`, xoá `.claude/rules/devsetup.md` và `.claude/hooks/review-gate.py` |
| Gỡ Cách C | Xoá nội dung Setup script |

## Phát triển devsetup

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
