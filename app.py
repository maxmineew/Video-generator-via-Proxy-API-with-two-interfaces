import os
import threading
import uuid
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, send_file

from request import generate_video_with_progress

load_dotenv()

app = Flask(__name__)
tasks: dict[str, dict] = {}


def _run_generation(task_id: str, prompt: str) -> None:
    tasks[task_id] = {"status": "queued", "progress": 0, "message": "Task created", "file_path": None}

    def on_progress(status: str, progress: int) -> None:
        tasks[task_id]["status"] = status
        tasks[task_id]["progress"] = progress
        tasks[task_id]["message"] = f"Status: {status}"

    try:
        result = generate_video_with_progress(prompt, seconds=4, on_progress=on_progress)
        tasks[task_id]["status"] = result["status"]
        tasks[task_id]["progress"] = result["progress"]
        tasks[task_id]["file_path"] = result["file_path"]
        tasks[task_id]["message"] = "Video is ready" if result["status"] == "completed" else (result["error"] or "Failed")
    except Exception as exc:
        tasks[task_id]["status"] = "failed"
        tasks[task_id]["message"] = str(exc)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/generate")
def generate():
    data = request.get_json(silent=True) or {}
    prompt = (data.get("prompt") or "").strip()
    if not prompt:
        return jsonify({"error": "prompt is required"}), 400

    task_id = str(uuid.uuid4())
    tasks[task_id] = {"status": "queued", "progress": 0, "message": "Queued", "file_path": None}

    worker = threading.Thread(target=_run_generation, args=(task_id, prompt), daemon=True)
    worker.start()
    return jsonify({"task_id": task_id})


@app.get("/status/<task_id>")
def status(task_id: str):
    task = tasks.get(task_id)
    if not task:
        return jsonify({"error": "task not found"}), 404
    return jsonify(task)


@app.get("/download/<task_id>")
def download(task_id: str):
    task = tasks.get(task_id)
    if not task:
        return jsonify({"error": "task not found"}), 404
    if task.get("status") != "completed" or not task.get("file_path"):
        return jsonify({"error": "video is not ready"}), 400

    file_path = Path(task["file_path"])
    if not file_path.exists():
        return jsonify({"error": "file not found"}), 404
    return send_file(file_path, as_attachment=True)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(debug=False, host="0.0.0.0", port=port)
