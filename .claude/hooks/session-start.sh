#!/usr/bin/env bash
# Container cloud mới chưa có plugin nào, nên cài mọi plugin đang bật trong .claude/settings.json.
# Plugin nào lỗi thì báo lại, không chặn session.
set -uo pipefail

[[ "${CLAUDE_CODE_REMOTE:-}" == "true" ]] || exit 0
cd "${CLAUDE_PROJECT_DIR:?}" || exit 0

emit() { printf '{"systemMessage": "%s"}\n' "$1"; }

# dòng đầu: nguồn marketplace; các dòng sau: plugin đang bật
list="$(python3 -I -c '
import json
s = json.load(open(".claude/settings.json", encoding="utf-8"))
for m in s.get("extraKnownMarketplaces", {}).values():
    print("M", m["source"].get("repo") or m["source"]["path"])
for p, on in s.get("enabledPlugins", {}).items():
    if on:
        print("P", p)
')" || { emit "devsetup: không đọc được .claude/settings.json"; exit 0; }

failed=()
while read -r kind value; do
  case "$kind" in
    M) claude plugin marketplace add "$value" </dev/null >/dev/null 2>&1 || failed+=("$value") ;;
    P) claude plugin install "$value" --scope user </dev/null >/dev/null 2>&1 || failed+=("$value") ;;
  esac
done <<<"$list"

if ((${#failed[@]})); then
  emit "devsetup: cài lỗi ${failed[*]}. Lỗi ở devsetup@devsetup thì cổng chặn push đang tắt."
else
  emit "devsetup: đã cài đủ plugin"
fi
exit 0
