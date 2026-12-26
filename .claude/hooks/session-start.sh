#!/usr/bin/env bash
# Container cloud mới chưa có plugin nào, nên cài mọi plugin đang bật trong .claude/settings.json.
# Plugin nào lỗi thì báo lại, không chặn session.
set -uo pipefail

[[ "${CLAUDE_CODE_REMOTE:-}" == "true" ]] || exit 0
cd "${CLAUDE_PROJECT_DIR:?}" || exit 0

emit() { printf '{"systemMessage": "%s"}\n' "$1"; }

# "M nguồn tên" cho marketplace github/directory (kiểu khác Claude Code tự xử lý), "P plugin" cho plugin đang bật
list="$(python3 -I -c '
import json
s = json.load(open(".claude/settings.json", encoding="utf-8"))
for name, m in s.get("extraKnownMarketplaces", {}).items():
    source = m["source"].get("repo") or m["source"].get("path")
    if source:
        print("M", name, source)
for p, on in s.get("enabledPlugins", {}).items():
    if on:
        print("P", p)
')" || { emit "devsetup: không đọc được .claude/settings.json"; exit 0; }

failed=()
stale=()
# máy giữ lại từ session trước có marketplace và plugin cũ: add/install không làm mới, phải update
while read -r kind name value; do
  case "$kind" in
    M)
      claude plugin marketplace add "$value" </dev/null >/dev/null 2>&1 || failed+=("$value")
      claude plugin marketplace update "$name" </dev/null >/dev/null 2>&1 || stale+=("$name") ;;
    P)
      if claude plugin install "$name" --scope user </dev/null >/dev/null 2>&1; then
        claude plugin update "$name" --scope user </dev/null >/dev/null 2>&1 || true
      else
        failed+=("$name")
      fi ;;
  esac
done <<<"$list"

msg="devsetup: đã cài đủ plugin"
if ((${#failed[@]})); then
  msg="devsetup: cài lỗi ${failed[*]}. Lỗi ở devsetup@devsetup thì cổng chặn push có thể đang tắt."
fi
if ((${#stale[@]})); then
  msg="$msg Chưa làm mới được marketplace ${stale[*]}, plugin có thể là bản cũ."
fi
emit "$msg"
exit 0
