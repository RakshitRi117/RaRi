"""Chat history stored as one atomic JSON file per conversation."""

import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

from settings import path_for


def chat_folder():
    return path_for("CHAT_FOLDER", ".rari/chats")


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        dir=path.parent, mode="w", encoding="utf-8", delete=False, suffix=".tmp"
    ) as temp:
        try:
            json.dump(data, temp, ensure_ascii=False, indent=2)
            temp.flush()
            os.fsync(temp.fileno())
        except BaseException:
            temp.close()
            Path(temp.name).unlink(missing_ok=True)
            raise
    try:
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def save_chat(path, messages):
    now = datetime.now()
    if path is None:
        path = chat_folder() / now.strftime("%Y-%m-%d_%H-%M-%S_%f.json")
    data = {
        "title": messages[0]["content"][:40].replace("\n", " "),
        "updated": now.isoformat(sep=" ", timespec="microseconds"),
        "messages": messages,
    }
    write_json(path, data)
    return str(path)


def load_chat(path):
    """Ignore corrupt files and unrelated JSON in the chat folder."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("messages"), list):
        return None
    if not all(isinstance(data.get(k, ""), str) for k in ("title", "updated")):
        return None
    if not data["messages"] or not all(
        isinstance(m, dict)
        and m.get("role") in ("assistant", "user", "tool")
        and isinstance(m.get("content"), str)
        for m in data["messages"]
    ):
        return None
    return data


def list_chats():
    chats = []
    for path in chat_folder().glob("*.json"):
        if path.is_symlink():
            continue
        data = load_chat(path)
        if data is not None:
            chats.append({
                "path": str(path),
                "title": data.get("title", "(untitled)"),
                "updated": data.get("updated", ""),
                "count": len(data["messages"]),
            })
    return sorted(chats, key=lambda chat: chat["updated"], reverse=True)
