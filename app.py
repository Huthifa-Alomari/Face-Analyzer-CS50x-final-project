import os
import uuid
import json
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename

from helpers.face_engine import analyze_image


# ================== APP ==================
app = Flask(__name__)


# ================== PATHS ==================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
DATA_FOLDER = os.path.join(BASE_DIR, "data")
HISTORY_FILE = os.path.join(DATA_FOLDER, "history.json")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DATA_FOLDER, exist_ok=True)


# ================== SETTINGS ==================
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


# ================== HELPERS ==================
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def load_history():
    if not os.path.exists(HISTORY_FILE):
        return {"attempts": []}

    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_history(data):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ================== ROUTES ==================
@app.route("/", methods=["GET"])
def index():
    history = load_history()
    return render_template("index.html", attempts=history["attempts"])


@app.route("/analyze", methods=["POST"])
def analyze():
    files = request.files.getlist("photos")

    results = {
        "clear": [],
        "uncertain": [],
        "none": []
    }
    faces = {}

    for f in files:
        if not f or f.filename == "":
            continue
        if not allowed_file(f.filename): # type: ignore
            continue

        original = secure_filename(f.filename) # type: ignore
        ext = original.rsplit(".", 1)[1].lower()
        unique_name = f"{uuid.uuid4().hex}.{ext}"

        save_path = os.path.join(UPLOAD_FOLDER, unique_name)
        f.save(save_path)

        analysis = analyze_image(save_path)
        category = analysis["category"]

        results[category].append(unique_name)
        faces[unique_name] = analysis["faces"]

    total = sum(len(v) for v in results.values())
    if total == 0:
        return redirect(url_for("index"))

    # new Attempt 
    attempt = {
        "id": uuid.uuid4().hex,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "images": results,
        "faces": faces,
        "total": total
    }

    history = load_history()
    history["attempts"].insert(0, attempt)
    save_history(history)

    return redirect(url_for("view_attempt", attempt_id=attempt["id"]))


@app.route("/attempt/<attempt_id>")
def view_attempt(attempt_id):
    history = load_history()
    attempt = next((a for a in history["attempts"] if a["id"] == attempt_id), None)

    if not attempt:
        return "Attempt not found", 404

    return render_template("attempt.html", attempt=attempt)


@app.route("/history/delete/<attempt_id>", methods=["POST"])
def delete_attempt(attempt_id):
    history = load_history()
    history["attempts"] = [a for a in history["attempts"] if a["id"] != attempt_id]
    save_history(history)

    return redirect(url_for("index"))


# ================== RUN ==================
if __name__ == "__main__":
    app.run(debug=True)
