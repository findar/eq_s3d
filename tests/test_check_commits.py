"""scripts/check_commits.py and its hook, on a throwaway repo (S-461 task 3)."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_commits  # noqa: E402
import install_hooks  # noqa: E402

CORPUS = "tests/fixtures/equiv/fast.json"


class Repo:
    def __init__(self, path: Path):
        self.path = path

    def git(self, *args: str, ok: bool = True) -> subprocess.CompletedProcess:
        r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
                           cwd=self.path, capture_output=True, text=True)
        assert not ok or r.returncode == 0, r.stderr
        return r

    def write(self, rel: str, text: str) -> None:
        f = self.path / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        self.git("add", rel)

    def commit(self, subject: str, ok: bool = True) -> subprocess.CompletedProcess:
        return self.git("commit", "-m", subject, ok=ok)

    def bad(self, commits: str) -> list[str]:
        return check_commits.check_range(commits, self.path)


@pytest.fixture
def repo(tmp_path: Path) -> Repo:
    r = Repo(tmp_path / "r")
    r.path.mkdir()
    r.git("init", "-q", "-b", "master")
    r.write("a.py", "1\n")
    r.commit("Start")
    return r


def test_a_move_may_not_change_its_own_checks(repo: Repo) -> None:
    repo.write("scripts/equiv.py", "FAST = ()\n")
    repo.commit("Move: a thing")
    assert len(repo.bad("HEAD~1..HEAD")) == 1


@pytest.mark.parametrize("subject, passes", [
    ("Behaviour: new record", True), ("Move: a thing", False), ("Tidy the corpus", False)])
def test_a_corpus_change_needs_the_prefix(repo: Repo, subject: str, passes: bool) -> None:
    repo.write(CORPUS, subject)
    repo.commit(subject)
    repo.write("a.py", "2\n")
    repo.commit("Move: no corpus change")
    assert (repo.bad("HEAD~2..HEAD") == []) is passes


def test_a_merge_answers_for_its_own_changes_only(repo: Repo) -> None:
    repo.git("checkout", "-q", "-b", "side")
    repo.write(CORPUS, "side\n")
    repo.commit("Behaviour: side")
    repo.git("checkout", "-q", "master")
    repo.write("b.py", "1\n")
    repo.commit("Move: other work")
    repo.git("merge", "-q", "--no-ff", "side", "-m", "Merge side")
    assert repo.bad("HEAD~1..HEAD") == []
    repo.write(CORPUS, "changed in the merge\n")
    repo.git("commit", "-q", "--amend", "-m", "Merge side")
    assert len(repo.bad("HEAD~1..HEAD")) == 1


def test_the_hook_rejects_and_lets_a_merge_through(repo: Repo) -> None:
    (repo.path / "scripts").mkdir()
    shutil.copy(ROOT / "scripts" / "check_commits.py", repo.path / "scripts")
    assert install_hooks.install(repo.path)[0]
    repo.write(CORPUS, "x\n")
    refused = repo.commit("Move: sneaky", ok=False)
    assert refused.returncode != 0 and "Behaviour:" in refused.stderr
    repo.git("checkout", "-q", "-b", "side")
    repo.commit("Behaviour: meant")
    repo.git("checkout", "-q", "master")
    repo.write("b.py", "1\n")
    repo.commit("Move: other work")
    repo.git("merge", "-q", "--no-ff", "side", "-m", "Merge side")


def test_another_hook_is_left_alone(repo: Repo) -> None:
    hook = repo.path / ".git" / "hooks" / "commit-msg"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    ok, said = install_hooks.install(repo.path)
    assert not ok and "left alone" in said
    assert hook.read_text(encoding="utf-8") == "#!/bin/sh\nexit 0\n"
