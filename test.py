import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python test.py <video_id>")
        raise SystemExit(1)

    video_id = sys.argv[1]
    api_key = os.getenv("PROXY_API_KEY")
    if not api_key:
        raise RuntimeError("PROXY_API_KEY is not set in .env")

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.proxyapi.ru/openai/v1",
    )

    info = client.videos.retrieve(video_id)
    progress = getattr(info, "progress", 0)
    print(f"ID: {info.id}")
    print(f"Status: {info.status}")
    print(f"Progress: {progress}%")


if __name__ == "__main__":
    main()
