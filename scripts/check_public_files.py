"""Catch local artifacts in the Git index. Review actual changes before each push."""

import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
PRIVATE_DIRS = {
    ".rari", ".venv", "venv", "__pycache__", "chat_history", "chats",
    "chroma", "chromadbstorage", "node_modules", "private", "secrets",
}
PRIVATE_NAME = re.compile(
    r"(^\.env($|\.)|^vector_store.*\.json$|\.sqlite|\.pem$|\.key$|\.pyc$|"
    r"credentials.*\.json$|^token\.json$|^secrets?\.json$)", re.I
)
CREDENTIAL = re.compile(
    rb"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    rb"\b(?:sk-(?:proj-)?[a-zA-Z0-9_-]{22,}|gh[pousr]_[0-9a-zA-Z]{22,}|"
    rb"github_pat_[\w]{25,}|AIza[0-9a-zA-Z_-]{30,}|AKIA[0-9A-Z]{16})"
)


def private(path):
    p = PurePosixPath(path.lower())
    return bool(
        set(p.parts[:-1]) & PRIVATE_DIRS
        or (p.name != ".env.example" and PRIVATE_NAME.search(p.name))
        or (p.parts[0] == "knowledge_base" and p.suffix != ".txt")
    )


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    blocked = []
    for item in git("ls-files", "-s", "-z").split(b"\0"):
        if not item:
            continue
        meta, path = item.split(b"\t", 1)
        mode, oid, stage = meta.decode().split()
        path = path.decode("utf-8")
        if private(path) or mode not in ("100644", "100755") or stage != "0":
            blocked.append(path)
        elif CREDENTIAL.search(git("cat-file", "blob", oid)):
            blocked.append(path)
    if blocked:
        print("Review these paths before publishing", *blocked, sep="\n", file=sys.stderr)
        return 1
    print("No local artifacts or recognized credential patterns in the Git index.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
