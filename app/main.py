import os
import random

from flask import Flask, jsonify, render_template, request

from app.storage import get_history, load_existing_macs, save_mac

app = Flask(__name__)

FIRST_OCTET = os.environ.get("FIRST_OCTET", "").strip()
OCTET_SEPARATOR = os.environ.get("OCTET_SEPARATOR", ":")

# Locally-administered unicast suffixes: bit 1 of first octet = 1 (local),
# bit 0 = 0 (unicast). Valid second hex digits: 2, 6, A, E.
LOCAL_ADMIN_SUFFIXES = ["2", "6", "A", "E"]


def _random_hex():
    return format(random.randint(0, 255), "02X")


def _generate_first_octet():
    if FIRST_OCTET:
        return FIRST_OCTET.upper().zfill(2)
    high_nibble = format(random.randint(0, 15), "X")
    low_nibble = random.choice(LOCAL_ADMIN_SUFFIXES)
    return high_nibble + low_nibble


def generate_mac():
    existing = load_existing_macs()
    for _ in range(10000):
        octets = [_generate_first_octet()] + [_random_hex() for _ in range(5)]
        mac = OCTET_SEPARATOR.join(octets)
        if mac not in existing:
            return mac
    raise RuntimeError("Unable to generate a unique MAC address")


@app.route("/")
def index():
    mac = generate_mac()
    save_mac(mac)
    return render_template("index.html", mac=mac, separator=OCTET_SEPARATOR)


@app.route("/history")
def history():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    data = get_history(page=page, per_page=per_page)
    return render_template("history.html", data=data)


@app.route("/api/generate")
def api_generate():
    note = request.args.get("note", "")
    mac = generate_mac()
    save_mac(mac, note=note)
    return jsonify({"mac": mac, "note": note})


@app.route("/api/generate", methods=["POST"])
def api_generate_post():
    body = request.get_json(silent=True) or {}
    note = body.get("note", "")
    mac = generate_mac()
    save_mac(mac, note=note)
    return jsonify({"mac": mac, "note": note})


@app.route("/api/delete", methods=["POST"])
def api_delete():
    body = request.get_json(silent=True) or {}
    mac = body.get("mac", "")
    if not mac:
        return jsonify({"error": "mac is required"}), 400

    from app.storage import delete_mac
    deleted = delete_mac(mac)
    if not deleted:
        return jsonify({"error": "mac not found"}), 404
    return jsonify({"deleted": mac})


@app.route("/api/save-note", methods=["POST"])
def api_save_note():
    body = request.get_json(silent=True) or {}
    mac = body.get("mac", "")
    note = body.get("note", "")
    if not mac:
        return jsonify({"error": "mac is required"}), 400

    from app.storage import DATA_FILE
    import json
    import fcntl

    lock_path = DATA_FILE + ".lock"
    with open(lock_path, "w") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        try:
            if not os.path.exists(DATA_FILE):
                return jsonify({"error": "mac not found"}), 404
            with open(DATA_FILE, "r") as f:
                entries = json.load(f)
            found = False
            for entry in entries:
                if entry["mac"] == mac:
                    entry["note"] = note
                    found = True
                    break
            if not found:
                return jsonify({"error": "mac not found"}), 404
            with open(DATA_FILE, "w") as f:
                json.dump(entries, f, indent=2)
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)

    return jsonify({"mac": mac, "note": note})
