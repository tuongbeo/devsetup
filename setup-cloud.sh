#!/bin/bash
# Dán vào ô "Setup script" của cloud environment (claude.ai/code). Áp dụng cho mọi session
# dùng environment đó, với bất kỳ repo nào. Lỗi chỉ in cảnh báo, không làm hỏng session.
base=https://raw.githubusercontent.com/tuongbeo/devsetup/main
d=$(mktemp -d)
for f in install.py plugins/kit/rules.md plugins/kit/rules-background.md \
         plugins/kit/hooks/review-gate.py plugins/kit/skills/dev-flow/SKILL.md; do
  mkdir -p "$d/$(dirname "$f")"
  curl -fsSL --retry 3 --retry-all-errors --connect-timeout 10 --max-time 30 "$base/$f" -o "$d/$f" || { echo "devsetup: không tải được $f"; exit 0; }
done
python3 "$d/install.py" --user || echo "devsetup: cài thất bại"
exit 0
