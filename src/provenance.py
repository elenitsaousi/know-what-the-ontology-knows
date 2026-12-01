"""Code version of this repository, recorded in every run and verifier config."""

from pathlib import Path
import subprocess


CODE_ROOT = Path(__file__).resolve().parents[1]


def git(*arguments, root=CODE_ROOT):
    try:
        result = subprocess.run(["git", *arguments], cwd=root, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def code_version(root=CODE_ROOT):
    """{"commit", "tag", "dirty"}: tag is set only when HEAD is exactly a tagged commit;
    dirty is true when tracked files differ from that commit (outputs in ignored
    folders such as results/ do not count)."""
    commit = git("rev-parse", "HEAD", root=root)
    status = git("status", "--porcelain", "--untracked-files=no", root=root)
    return {
        "commit": commit,
        "tag": git("describe", "--tags", "--exact-match", "HEAD", root=root) if commit else None,
        "dirty": None if status is None else bool(status),
    }
