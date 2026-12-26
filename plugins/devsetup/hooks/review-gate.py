#!/usr/bin/env python3
"""Chặn `git push` / `gh pr create` của Claude khi commit được đẩy chưa được đánh dấu đã review.

PreToolUse hook (đọc JSON từ stdin). `review-gate.py mark` đánh dấu HEAD hiện tại.
Nguyên tắc: thấy push mà không kiểm chứng được thì chặn.
Đây là lời nhắc chắc tay, không phải ranh giới bảo mật: script, alias và tool MCP không bị kiểm tra.
"""
import json
import os
import re
import shlex
import subprocess
import sys

# lệnh được phép đứng cùng push; mọi thứ khác có thể đổi HEAD hoặc thư mục
COMPANIONS = {"cd", "echo", "cat", "head", "tail", "grep", "true"}
READONLY_GIT = {"status", "log", "diff"}
# cờ push được phép; cờ khác (ép, xoá, đẩy thêm ref, đổi remote) thì chặn
PUSH_FLAGS = {"-u", "--set-upstream", "-v", "--verbose", "-q", "--quiet", "--porcelain", "--progress",
              "--no-progress", "--atomic", "--no-verify", "--dry-run", "-o", "--push-option"}
ALONE = "Chạy lệnh push thành một lệnh riêng, dạng `git -C <đường dẫn thật> push ...`."
TAKES_VALUE = r"-[uvqn]*o|--push-option"  # cờ push lấy tham số kế tiếp làm giá trị
MAYBE_PUSH = re.compile(r"\bgit\b[^\n;&|]*\bpush\b|\bgh\b[^\n;&|]*\bpr\s+(create|new)\b")


def git(cwd, *args):
    r = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def marker(cwd):
    path = git(cwd, "rev-parse", "--git-path", "claude-reviewed")
    return os.path.join(cwd, path) if path else None


def mark():
    cwd = os.getcwd()
    head = git(cwd, "rev-parse", "HEAD")
    if not head:
        sys.exit("review-gate: không ở trong repo git có commit")
    if git(cwd, "status", "--porcelain", "--untracked-files=no") != "":  # None là không kiểm tra được
        sys.exit("review-gate: còn thay đổi chưa commit hoặc git status lỗi, chưa đánh dấu")
    with open(marker(cwd), "w") as f:
        f.write(head)
    print(f"Đã đánh dấu review cho {head[:7]}")


def clean(command):
    """Bỏ thân heredoc, nối dòng, comment và chuyển hướng (giữ nguyên chuỗi trong ngoặc)."""
    command = clean_heredocs(command)
    return re.sub(
        r"""("(?:\\.|[^"\\])*"|'[^']*')|(?<![^\s;&|()])#[^\n]*|\d*>&\d+|&?\d*>>?[ \t]*[\w./~-]+""",
        lambda m: m.group(1) or "", command)


def clean_heredocs(command):
    command = command.replace("\\\n", " ")

    def heredoc(m):
        # thân heredoc đưa vào shell là lệnh sẽ chạy, phải giữ lại
        fed_to_shell = re.search(r"(?:^|[;&|\n(])[ \t]*(?:(?:sudo|env|\w+=\S*)[ \t]+)*(?:\S*/)?(?:bash|sh|zsh)(?![\w.-])[^\n;&|]*$",
                                 m.string[:m.start()])
        # không nháy quanh tên thì bash chạy $(...) trong thân, cũng phải giữ
        runs = not m.group(1) and re.search(r"\$\(|`", m.group(4))
        return m.group(0) if fed_to_shell or runs else m.group(3)

    return re.sub(r"(?<!<)<<(?!<)-?[ \t]*(['\"]?)([\w.-]+)\1([^\n]*)\n((?:.*?\n)??)[ \t]*\2(?=\n|$)", heredoc, command, flags=re.S)


def tokens(command):
    lex = shlex.shlex(clean(command), posix=True, punctuation_chars="();<>|&\n`")
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    lex.commenters = ""
    return lex


def is_operator(tok):
    return bool(tok) and all(c in "();<>|&\n`" for c in tok)


def segments(command):
    seg = []
    for tok in tokens(command):
        if is_operator(tok):
            yield seg
            seg = []
        else:
            seg.append(tok)
    yield seg


def find_push(seg):
    """(chương trình, tuỳ chọn trước lệnh con, tham số) nếu đoạn này push hoặc tạo PR."""
    for i, tok in enumerate(seg):
        prog = os.path.basename(tok)
        if prog not in ("git", "gh"):
            continue
        rest, opts = seg[i + 1:], []
        while rest and rest[0].startswith("-"):
            n = 2 if rest[0] in ("-C", "-c", "-R", "--repo", "--git-dir", "--work-tree", "--namespace", "--config-env") else 1
            opts += rest[:n]
            rest = rest[n:]
        if prog == "gh" and rest[:1] == ["pr"]:  # cờ có thể đứng giữa `pr` và `create`
            sub = rest[1:]
            while sub and sub[0].startswith("-"):
                sub = sub[2 if sub[0] in ("-R", "--repo") else 1:]
            rest = ["pr", *sub]
        if prog == "git" and rest[:1] == ["push"]:
            return prog, opts, rest[1:]
        if prog == "gh" and rest[:1] == ["pr"] and rest[1:2] in (["create"], ["new"]):
            return prog, opts, rest[2:]
    return None


def nested(seg):
    """Lệnh giấu trong `bash -c "..."`, "$(...)" hoặc backtick."""
    shell = any(os.path.basename(t) in ("bash", "sh", "zsh", "eval") for t in seg)
    for tok in seg:
        if shell and " " in tok:
            yield tok
        else:
            for a, b in re.findall(r"\$\((.*)\)|`([^`]*)`", tok, flags=re.S):
                yield a or b


def has_push(command):
    return any(find_push(s) or any(has_push(n) for n in nested(s)) for s in segments(command))


def has_substitution(command):
    """$(...) hoặc backtick bash sẽ chạy: bỏ qua phần trong nháy đơn và heredoc có nháy."""
    heredoc = r"(?<!<)<<(?!<)-?[ \t]*(['\"])([\w.-]+)\1[^\n]*\n(?:.*?\n)??[ \t]*\2"
    command = re.sub(r"\$\(cat " + heredoc + r"\n[ \t]*\)", "", command, flags=re.S)  # thân PR/commit
    command = re.sub(heredoc + r"(?=\n|$)", "", command, flags=re.S)
    command = re.sub(r"""("(?:\\.|[^"\\])*")|'[^']*'|(?<![^\s;&|()])#[^\n]*""", lambda m: m.group(1) or "", command)
    command = re.sub(r"\\.", "", command)  # \` và \$( là chữ thường
    return "$(" in command or "`" in command


def writes_file(command):
    """Chuyển hướng ra file (có thể ghi đè marker hoặc .git) khác /dev/null."""
    bare = re.sub(r"""("(?:\\.|[^"\\])*"|'[^']*')|(?<![^\s;&|()])#[^\n]*""",
                  lambda m: '"q"' if m.group(1) else "", clean_heredocs(command))
    targets = re.findall(r">>?[ \t]*(&[0-9-]|[^\s;&|()<>]*)", bare)
    return any(not t.startswith("&") and t != "/dev/null" for t in targets)


def unsafe_shell(command):
    """Cú pháp làm HEAD, thư mục hoặc marker lúc push khác với thứ hook đã kiểm tra."""
    if has_substitution(command) or writes_file(command):
        return True
    toks = list(tokens(command))
    while toks and is_operator(toks[0]) and not toks[0].strip(";\n"):
        del toks[0]
    for i, tok in enumerate(toks):
        if is_operator(tok):
            if set(tok) & set("()`") or "||" in tok:
                return True
        # cd chỉ được đứng đầu lệnh và nối bằng && ; hoặc xuống dòng
        elif tok == "cd" and (i == 0 or is_operator(toks[i - 1])):
            end = next((t for t in toks[i + 1:] if is_operator(t)), "")
            if i or end.replace("\n", "") not in ("&&", ";", ""):
                return True
    return False


def unsafe_push(opts, args):
    """Cờ, config hoặc tham số hook không kiểm chứng được; trả về nó, không thì None."""
    for flag, value in zip(opts, opts[1:] + [""]):
        if flag.startswith("--config-env") or (flag == "-c" and value.lower().startswith(("push.", "remote."))):
            return f"{flag} {value}".strip()
    skip = False
    for a in args:
        if skip:
            skip = False
        elif a.startswith(("+", ":")) or "$" in a or "{" in a:
            return a
        elif a.startswith("--"):
            if a.split("=", 1)[0] not in PUSH_FLAGS:
                return a
            skip = a == "--push-option"
        elif a.startswith("-"):
            bundle = a[1:].split("o", 1)  # -o nhận phần còn lại làm giá trị
            if set(bundle[0]) - set("uvqn"):
                return a
            skip = len(bundle) == 2 and not bundle[1]
    return None


def is_dry_run(args):
    """-n đứng sau -o (kể cả gộp như -qo) là giá trị của -o, không phải dry-run."""
    return any((a == "--dry-run" or re.fullmatch(r"-[uvqn]*n[uvqn]*", a))
               and (not i or not re.fullmatch(TAKES_VALUE, args[i - 1])) for i, a in enumerate(args))


def pushed_refs(prog, args):
    """Các ref sẽ được đẩy."""
    if prog == "gh":
        for i, a in enumerate(args):
            m = re.match(r"(?:--head(?:=|$)|-[a-zA-Z]*?H=?)(.*)", a)
            if m:
                value = m.group(1) or "".join(args[i + 1:i + 2])
                return [value.split(":")[-1]]
        return ["HEAD"]
    words, skip = [], False
    for a in args:
        if skip:
            skip = False
        elif re.fullmatch(TAKES_VALUE, a):
            skip = True
        elif not a.startswith("-"):
            words.append(a)
    sources = [r.lstrip("+").split(":")[0] for r in words[1:]]
    return [s for s in sources if s] if sources else ["HEAD"]


def check(command, cwd):
    """Trả về lý do chặn, hoặc None."""
    segs = [s for s in segments(command) if s]
    if not has_push(command):
        return None
    if unsafe_shell(command):
        return ALONE
    for seg in segs:
        while seg and re.match(r"\w+=", seg[0]):
            if re.match(r"GIT_(DIR|WORK_TREE|COMMON_DIR|NAMESPACE|CONFIG)", seg[0]):  # đổi repo hoặc config mà hook không thấy
                return ALONE
            seg = seg[1:]
        if not seg:
            continue
        found = find_push(seg)
        prog = os.path.basename(seg[0])
        if not found:
            if any(has_push(n) for n in nested(seg)):
                return ALONE
            if prog == "cd":
                target = seg[-1]
                if len(seg) < 2 or target == "-" or "$" in target or "`" in target or cwd is None:
                    cwd = None
                else:
                    cwd = os.path.join(cwd, os.path.expanduser(target))
            elif any(t.startswith("--output") for t in seg) or not (
                    prog in COMPANIONS or (prog == "git" and seg[1:2] and seg[1] in READONLY_GIT)):
                return ALONE
            continue
        kind, opts, args = found
        if prog != kind or {"--git-dir", "--work-tree"} & {o.split("=")[0] for o in opts}:
            return ALONE
        if kind == "git":
            bad = unsafe_push(opts, args)
            if bad:
                return (f"Cổng chặn không cho `{bad}` (chỉ nhận push thường: không ép, xoá, --all/--tags, "
                        "đổi remote hay biến shell). Cần thật thì người dùng tự gõ lệnh.")
            if is_dry_run(args):
                continue
        repo = cwd
        for flag, value in zip(opts, opts[1:]):
            if flag == "-C" and repo is not None:
                repo = None if "$" in value or "`" in value else os.path.join(repo, os.path.expanduser(value))
        head = repo and git(repo, "rev-parse", "HEAD")
        if not head:
            return f"Không xác định được repo sẽ push. {ALONE}"
        refs = pushed_refs(kind, args)
        try:
            with open(marker(repo)) as f:
                reviewed = f.read().strip()
        except OSError:
            reviewed = ""
        for ref in refs:
            sha = git(repo, "rev-parse", "--verify", "-q", ref + "^{commit}")
            if not sha or sha != reviewed:
                return (f"{ref} ({(sha or '?')[:7]}) của {os.path.realpath(repo)} chưa được review. Làm theo mục "
                        "'Review trước khi push' trong quy tắc đầu phiên, sau đó chạy "
                        f"`python3 \"{os.path.abspath(__file__)}\" mark` trong repo đó.")
    return None


def decide(command, cwd):
    try:
        return check(command, cwd)
    except Exception as e:  # hook lỗi thì Claude Code vẫn chạy lệnh, nên phải tự chặn
        if MAYBE_PUSH.search(command.replace("\\\n", " ")):
            return f"Không kiểm tra được lệnh ({type(e).__name__}). {ALONE}"
    return None


def main():
    if sys.argv[1:] == ["mark"]:
        return mark()
    data = json.load(sys.stdin)
    command = data.get("tool_input", {}).get("command", "")
    if not re.search(r"push|\bpr\b", command):
        return
    reason = decide(command, data.get("cwd") or os.getcwd())
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}, ensure_ascii=False))


if __name__ == "__main__":
    main()
