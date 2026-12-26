#!/usr/bin/env bash
# Container cloud mới chưa có plugin nào, nên cài mọi plugin đang bật trong .claude/settings.json.
# Plugin nào lỗi thì báo lại, không chặn session.
set -uo pipefail

[[ "${CLAUDE_CODE_REMOTE:-}" == "true" ]] || exit 0
cd "${CLAUDE_PROJECT_DIR:?}" || exit 0

emit() { printf '{"systemMessage": "%s"}\n' "$1"; }

# "M tên nguồn" cho mọi marketplace (nguồn "-" nếu không phải github/directory), "P plugin" cho plugin đang bật
read_settings() {
  python3 -I -c '
import json
s = json.load(open(".claude/settings.json", encoding="utf-8"))
for name, m in s.get("extraKnownMarketplaces", {}).items():
    source = m["source"].get("repo") or m["source"].get("path")
    print("M", name, source or "-")
for p, on in s.get("enabledPlugins", {}).items():
    if on:
        print("P", p)
'
}
list="$(read_settings)" || { emit "devsetup: không đọc được .claude/settings.json, chưa cài plugin và cổng chặn push"; exit 0; }

failed=()
stale=()
# máy giữ lại từ session trước có marketplace và plugin cũ: add/install không làm mới, phải update
while read -r kind name value; do
  [[ "$kind" == M ]] || continue
  [[ "$value" == - ]] || claude plugin marketplace add "$value" </dev/null >/dev/null 2>&1 || failed+=("$value")
  claude plugin marketplace update "$name" </dev/null >/dev/null 2>&1 || stale+=("$name")
done <<<"$list"

# đọc lại: `marketplace add` tự đổi tên plugin cũ (renames) ngay trong settings.json
list="$(read_settings)" || { emit "devsetup: không đọc được .claude/settings.json, chưa cài plugin và cổng chặn push"; exit 0; }
while read -r kind name _; do
  [[ "$kind" == P ]] || continue
  if claude plugin install "$name" --scope user </dev/null >/dev/null 2>&1; then
    claude plugin update "$name" --scope user </dev/null >/dev/null 2>&1 || stale+=("$name")
  else
    failed+=("$name")
  fi
done <<<"$list"

msg="devsetup: đã cài đủ plugin"
if ((${#stale[@]})); then
  msg="devsetup: Chưa cập nhật được ${stale[*]}. Plugin có thể là bản cũ."
fi
if ((${#failed[@]})); then
  msg="devsetup: cài lỗi ${failed[*]}. Lỗi ở devsetup@devsetup thì cổng chặn push có thể đang tắt."
  ((${#stale[@]})) && msg="$msg Chưa cập nhật được ${stale[*]}."
fi
emit "$msg"
exit 0
