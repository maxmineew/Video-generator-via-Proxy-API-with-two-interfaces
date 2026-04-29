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
DEFAULT_TIMEOUT_SEC = 90
DOWNLOAD_TIMEOUT_SEC = 180
MAX_RETRIES = 4
RETRY_DELAY_SEC = 5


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


def _request_with_retry(
    method: str,
    url: str,
    *,
    headers: dict,
    json: dict | None = None,
    timeout: int = DEFAULT_TIMEOUT_SEC,
) -> requests.Response:
    last_exc: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.request(method, url, headers=headers, json=json, timeout=timeout)
            # Retries only for transient HTTP errors.
            if response.status_code in (408, 429, 500, 502, 503, 504):
                raise requests.HTTPError(f"Transient HTTP {response.status_code}", response=response)
            response.raise_for_status()
            return response
        except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as exc:
            last_exc = exc
            if attempt == MAX_RETRIES:
                break
            time.sleep(RETRY_DELAY_SEC)
    raise RuntimeError(f"Proxy API request failed after {MAX_RETRIES} attempts: {last_exc}")


def _create_video(api_key: str, prompt: str, seconds: int, model: str) -> str:
    response = _request_with_retry(
        "POST",
        f"{BASE_URL}/videos",
        headers=_headers(api_key),
        json={"model": model, "prompt": prompt, "seconds": str(seconds)},
        timeout=DEFAULT_TIMEOUT_SEC,
    )
    return response.json()["id"]


def _retrieve_video(api_key: str, video_id: str) -> dict:
    response = _request_with_retry(
        "GET",
        f"{BASE_URL}/videos/{video_id}",
        headers=_headers(api_key),
        timeout=DEFAULT_TIMEOUT_SEC,
    )
    return response.json()


def _download_video(api_key: str, video_id: str, output_path: Path) -> None:
    response = _request_with_retry(
        "GET",
        f"{BASE_URL}/videos/{video_id}/content",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=DOWNLOAD_TIMEOUT_SEC,
    )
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
