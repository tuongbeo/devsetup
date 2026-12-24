#!/usr/bin/env python3
"""Chạy: python3 tests/test_review_gate.py"""
import importlib.util
import os
import pathlib
import subprocess
import tempfile

spec = importlib.util.spec_from_file_location(
    "gate", pathlib.Path(__file__).resolve().parents[1] / "plugins/kit/hooks/review-gate.py")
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
# sau khi review main
REVIEWED_OK = ["git push", "git push origin main", "git push 2>&1 | tail", "gh pr create --head main",
               "git status && git push", f"cd {repo} && git push -u origin HEAD",
               "git push -q -o ci.skip origin main", 'echo "a || (b)" && git push']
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
                 "git push origin --delete old", "git push -d origin old", "git push --prune origin main"]

fails = []


def expect(commands, denied):
    for c in commands:
        if bool(gate.decide(c, repo)) != denied:
            fails.append((c, "expected deny" if denied else "expected allow"))


expect(UNREVIEWED, True)
expect(HARMLESS, False)
os.chdir(repo)
gate.mark()
expect(REVIEWED_OK, False)
expect(REVIEWED_DENY, True)
for f in fails:
    print("FAIL", repr(f[0]), f[1])
total = len(UNREVIEWED + HARMLESS + REVIEWED_OK + REVIEWED_DENY)
print(f"{total - len(fails)}/{total} đúng")
raise SystemExit(bool(fails))
