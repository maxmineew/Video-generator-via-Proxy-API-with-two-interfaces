import os
import time
from pathlib import Path
from typing import Callable

from dotenv import load_dotenv
import requests

load_dotenv()

BASE_URL = "https://api.proxyapi.ru/openai/v1"
OUTPUT_DIR = Path(__file__).resolve().parent
ALLOWED_SECONDS = (4, 8, 12)


def _get_api_key() -> str:
    api_key = os.getenv("PROXY_API_KEY")
    if not api_key:
        raise RuntimeError("PROXY_API_KEY is not set in .env")
    return api_key


def _headers(api_key: str) -> dict:
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }


def _create_video(api_key: str, prompt: str, seconds: int, model: str) -> str:
    response = requests.post(
        f"{BASE_URL}/videos",
        headers=_headers(api_key),
        json={"model": model, "prompt": prompt, "seconds": str(seconds)},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["id"]


def _retrieve_video(api_key: str, video_id: str) -> dict:
    response = requests.get(
        f"{BASE_URL}/videos/{video_id}",
        headers=_headers(api_key),
        timeout=60,
    )
    response.raise_for_status()
    return response.json()


def _download_video(api_key: str, video_id: str, output_path: Path) -> None:
    response = requests.get(
        f"{BASE_URL}/videos/{video_id}/content",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=120,
    )
    response.raise_for_status()
    output_path.write_bytes(response.content)


def generate_video_with_progress(
    prompt: str,
    *,
    seconds: int = 4,
    model: str = "sora-2",
    poll_interval_sec: int = 3,
    on_progress: Callable[[str, int], None] | None = None,
) -> dict:
    """
    Generate a video and report progress through optional callback.

    Returns:
        dict: {"video_id", "status", "progress", "file_path", "error"}
    """
    if seconds not in ALLOWED_SECONDS:
        raise ValueError(f"seconds must be one of {ALLOWED_SECONDS}")

    api_key = _get_api_key()
    video_id = _create_video(api_key, prompt, seconds, model)

    while True:
        info = _retrieve_video(api_key, video_id)
        status = info.get("status", "queued")
        progress = int(info.get("progress", 0))

        if on_progress:
            on_progress(status, progress)

        if status in ("complete", "completed"):
            output_path = OUTPUT_DIR / f"generated_{video_id}.mp4"
            _download_video(api_key, video_id, output_path)
            return {
                "video_id": video_id,
                "status": "completed",
                "progress": 100,
                "file_path": str(output_path),
                "error": None,
            }

        if status == "failed":
            return {
                "video_id": video_id,
                "status": "failed",
                "progress": progress,
                "file_path": None,
                "error": "Video generation failed",
            }

        time.sleep(poll_interval_sec)


if __name__ == "__main__":
    result = generate_video_with_progress(
        "A cinematic drone shot flying above a futuristic neon city at night, reflective wet streets, holographic billboards, light rain, volumetric fog, realistic lighting, smooth camera motion"
    )
    print(result)
