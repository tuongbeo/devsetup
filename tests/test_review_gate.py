#!/usr/bin/env python3
"""Chạy: python3 tests/test_review_gate.py"""
import importlib.util
import os
import pathlib
import subprocess
import tempfile

spec = importlib.util.spec_from_file_location(
    "gate", pathlib.Path(__file__).resolve().parents[1] / "plugins/devsetup/hooks/review-gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

repo = tempfile.mkdtemp()


def git(*args):
    subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", *args],
                   check=True, capture_output=True)


git("init", "-q", "-b", "main")
git("commit", "-q", "--allow-empty", "-m", "a")
git("branch", "other")
git("switch", "-q", "other")
git("commit", "-q", "--allow-empty", "-m", "unreviewed")
git("switch", "-q", "main")
other_repo = tempfile.mkdtemp()  # repo thứ hai, không bao giờ được đánh dấu
subprocess.run(["git", "init", "-q", other_repo], check=True)
subprocess.run(["git", "-C", other_repo, "-c", "user.name=t", "-c", "user.email=t@t",
                "commit", "-q", "--allow-empty", "-m", "x"], check=True)

# bị chặn khi chưa review
UNREVIEWED = [
    "git push", "git push -u origin main", "git push 2>&1 | tail -3", f"cd {repo} && git push",
    f"cd -- {repo} && git push", f"git -C {repo} push", "git status # check first\ngit push",
    "echo a # don't\ngit push", "echo fix#1 && git push", "git \\\n push", "git -c a.b=c push",
    "if true; then git push; fi", "{ git push; }", "! git push", "timeout 60 git push", "sudo git push",
    'bash -c "git push"', 'echo "$(git push)"', "echo `git push`", "out=$(git push)",
    'git -C "$R" push', 'cd "$R" && git push', "cd /nonexistent && git push", f"pushd {repo} && git push",
    "git --git-dir .git push", "(cd /tmp && ls); git push", "ls | xargs -I{} git -C {} push",
    "cat > n <<EOF\ndon't\nEOF\ngit -C . push", "gh pr create --fill", "gh pr new", "gh -R o/r pr create",
    'git commit -m "$(cat <<\'EOF\'\nx\nEOF\n)" && git push', 'git push "unbalanced',
]
# không liên quan tới push: luôn cho qua
HARMLESS = [
    'echo "git push"', "git commit -m 'push button'", "git log --grep=push", "git push --dry-run",
    "cat > R.md <<'EOF'\ngit push\nEOF", "# git push\nls", "gh pr view 1",
]
# ghi file script có chứa lệnh push thì không phải push
HARMLESS += ["cat > deploy.sh <<'EOF'\ngit push origin main\nEOF", "cat > a/x.sh <<'EOF'\ngh pr create\nEOF"]
# heredoc tên có "-" hoặc "." vẫn chỉ là ghi file
HARMLESS += ["cat > x.md <<'END-OF-DOC'\nrun git push\nEND-OF-DOC", "cat > x.md <<EOF.1\ngit push\nEOF.1"]
# heredoc không nháy: bash vẫn chạy $(...) và backtick trong thân
UNREVIEWED += ["cat <<EOF-1\n$(git push -f)\nEOF-1", "cat <<EOF\n$(git push -f)\nEOF", "cat <<E.O\n`git push`\nE.O"]
# sau khi review main
REVIEWED_OK = ["git push", "git push origin main", "git push 2>&1 | tail", "gh pr create --head main",
               "git status && git push", f"cd {repo} && git push -u origin HEAD",
               "git push -q -o ci.skip origin main", 'echo "a || (b)" && git push',
               "# push\ncd . && git push", "cd . &&\ngit push", "cd .;\ngit push", "git push -uq origin main",
               "git push -oci.skip origin main", "git push 2>/dev/null", "gh pr create --body 'fix `foo` $(x)'",
               "gh pr create --body \"$(cat <<'EOF'\nit's `a` $(b)\nEOF\n)\""]
REVIEWED_DENY = ["git push origin other", "git push --all", "gh pr create --head other",
                 "git update-ref HEAD other && git push", "git commit --allow-empty -m x && git push",
                 "git push origin main other",
                 # xoá, ghi đè, hoặc làm HEAD/thư mục khác với thứ hook đã kiểm tra
                 "git branch -f main other && git push", "git remote set-url origin x && git push",
                 'echo "$(git commit --allow-empty -m x)" && git push', "echo `git commit` && git push",
                 f"true || cd {repo} && git push", f"(cd {repo}); git push", f"false && cd {repo}; git push",
                 f"cd {repo} & git push", "git push --repo origin other", "git push --follow-tags",
                 "git -c push.default=matching push", "git push --force origin main", "git push -uf origin main",
                 "git push --force-with-lease", "git push origin +main", "git push origin :main",
                 "git push origin --delete old", "git push -d origin old", "git push --prune origin main",
                 f"git -C {other_repo} push", f"cd {other_repo} && git push", "git --git-dir /x/.git push",
                 "git push -o -n -f origin other", "git push -n --no-dry-run --force origin other",
                 "git -c PUSH.followTags=true push", "git -c remote.origin.mirror=true push",
                 "git --config-env=push.default=X push", "gh pr create -Hother -f", "gh pr create -dHother",
                 "gh pr create --head=other", "gh pr -R o/r create --head other",
                 "bash <<'EOF'\ngit push -f origin main\nEOF", f"GIT_DIR={other_repo}/.git git push",
                 "git log -1 --output=.git/claude-reviewed && git push",
                 "git log -1 > .git/claude-reviewed && git push origin other",
                 "cat <<EOF\n$(git commit -m x)\nEOF\ngit push", "echo a && cd . && git push",
                 "git push {--force,origin} main", "git push $F",
                 'gh pr create --body "$(git commit -m x)"',
                 "git --git-dir=/x/.git push", "git --work-tree=/x push",
                 "git push -qo -n origin other", "git push -uo -n origin other",
                 "git push --push-option -n origin other", "git push -qo val origin other",
                 "cat <<<x\ngit push --force\nx",
                 "echo $'it\\'s'; git \\\n  push origin other"]

fails = []


def expect(commands, denied):
    for c in commands:
        if bool(gate.decide(c, repo)) != denied:
            fails.append((c, "expected deny" if denied else "expected allow"))


expect(UNREVIEWED, True)
expect(HARMLESS, False)
os.chdir(repo)
gate.mark()
# thân PR trong heredoc tên có "-" không phải lệnh chạy
REVIEWED_OK.append("gh pr create --body \"$(cat <<'END-MSG'\nfix `x`\nEND-MSG\n)\"")
expect(REVIEWED_OK, False)
expect(REVIEWED_DENY, True)
expect([r'''gh pr create --body "fix \`foo\` costs \$(x)"''', "GIT_TERMINAL_PROMPT=0 git push origin main"], False)
expect([r'''gh pr create --body "a \\$(git commit -m x)"''', "/bin/bash <<'EOF'\ngit push -f\nEOF",
        "sudo bash <<'EOF'\ngit push -f\nEOF", "GIT_CONFIG_GLOBAL=/x git push"], True)
# giá trị của -o gộp không bị đọc nhầm thành tên remote
if gate.pushed_refs("git", ["-qo", "val", "origin"]) != ["HEAD"]:
    fails.append(("pushed_refs -qo val origin", "expected HEAD"))
pathlib.Path(repo, "f").write_text("a")
git("add", "f")
try:
    gate.mark()
    fails.append(("mark khi còn thay đổi chưa commit", "expected refuse"))
except SystemExit:
    pass
for f in fails:
    print("FAIL", repr(f[0]), f[1])
total = len(UNREVIEWED + HARMLESS + REVIEWED_OK + REVIEWED_DENY)
print(f"{total - len(fails)}/{total} đúng")
raise SystemExit(bool(fails))
