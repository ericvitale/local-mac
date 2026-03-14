import json
import fcntl
import os
from datetime import datetime, timezone


DATA_FILE = os.environ.get("DATA_FILE", "/app/data/history.json")


def _read_file():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        try:
            return json.load(f)
        except (json.JSONDecodeError, ValueError):
            return []


def _write_file(entries):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(entries, f, indent=2)


def load_existing_macs():
    entries = _read_file()
    return {entry["mac"] for entry in entries}


def save_mac(mac, note=""):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    lock_path = DATA_FILE + ".lock"
    with open(lock_path, "w") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        try:
            entries = _read_file()
            entries.append({
                "mac": mac,
                "note": note,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            _write_file(entries)
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)


def delete_mac(mac):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    lock_path = DATA_FILE + ".lock"
    with open(lock_path, "w") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        try:
            entries = _read_file()
            original_len = len(entries)
            entries = [e for e in entries if e["mac"] != mac]
            if len(entries) == original_len:
                return False
            _write_file(entries)
            return True
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)


def get_history(page=1, per_page=10):
    entries = _read_file()
    entries.reverse()  # newest first
    total = len(entries)
    start = (page - 1) * per_page
    end = start + per_page
    return {
        "entries": entries[start:end],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": max(1, (total + per_page - 1) // per_page)
    }
