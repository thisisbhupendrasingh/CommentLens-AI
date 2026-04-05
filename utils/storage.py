"""
CommentLens AI — Persistent Comment Storage
Saves and loads user-posted comments to/from a local JSON file.
File location: commentlens/data/user_comments.json
"""

import json
import os
from datetime import datetime

# Path is relative to this file's location (utils/) → up one → data/
_BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORAGE_FILE = os.path.join(_BASE_DIR, "data", "user_comments.json")


def _load_raw() -> dict:
    """Read the JSON file. Returns empty dict if file doesn't exist or is corrupt."""
    if not os.path.exists(STORAGE_FILE):
        return {}
    try:
        with open(STORAGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def _save_raw(data: dict) -> None:
    """Write the full data dict back to disk atomically."""
    os.makedirs(os.path.dirname(STORAGE_FILE), exist_ok=True)
    tmp = STORAGE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, STORAGE_FILE)   # atomic rename — prevents corrupt files


def load_comments(video_id: str) -> list[dict]:
    """
    Load persisted user comments for a video.
    Returns a list of comment dicts, newest first.
    """
    return _load_raw().get(video_id, [])


def save_comment(video_id: str, comment: dict) -> None:
    """
    Persist a single new comment for a video.
    Inserts at position 0 (newest first) and writes to disk.
    """
    data = _load_raw()
    if video_id not in data:
        data[video_id] = []
    # Stamp with real datetime so it survives session resets
    comment = {**comment, "time": datetime.now().strftime("%d %b %Y, %H:%M")}
    data[video_id].insert(0, comment)
    _save_raw(data)


def delete_comment(video_id: str, text: str) -> None:
    """
    Remove a comment by its text content for a video and write to disk.
    Used when an abusive comment is purged after its 5s countdown.
    """
    data = _load_raw()
    if video_id in data:
        data[video_id] = [c for c in data[video_id] if c["text"] != text]
        _save_raw(data)


def sync_to_session(video_id: str, session_state) -> None:
    """
    On first load of a video, pull persisted comments into session state
    only if session state is empty for that video (avoids overwriting live state).
    """
    if not session_state["user_comments"].get(video_id):
        session_state["user_comments"][video_id] = load_comments(video_id)