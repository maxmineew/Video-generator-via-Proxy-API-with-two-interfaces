import os
import time
from pathlib import Path
from typing import Callable

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

BASE_URL = "https://api.proxyapi.ru/openai/v1"
OUTPUT_DIR = Path(__file__).resolve().parent
ALLOWED_SECONDS = (4, 8, 12)


def _get_client() -> OpenAI:
    api_key = os.getenv("PROXY_API_KEY")
    if not api_key:
        raise RuntimeError("PROXY_API_KEY is not set in .env")
    return OpenAI(api_key=api_key, base_url=BASE_URL)


def _download_video(client: OpenAI, video_id: str, output_path: Path) -> None:
    content = client.videos.download_content(video_id)
    output_path.write_bytes(content.read())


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

    client = _get_client()
    video = client.videos.create(model=model, prompt=prompt, seconds=str(seconds))
    video_id = video.id

    while True:
        info = client.videos.retrieve(video_id)
        status = info.status
        progress = int(getattr(info, "progress", 0))

        if on_progress:
            on_progress(status, progress)

        if status in ("complete", "completed"):
            output_path = OUTPUT_DIR / f"generated_{video_id}.mp4"
            _download_video(client, video_id, output_path)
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
