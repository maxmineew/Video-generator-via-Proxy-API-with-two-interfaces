from request import generate_video_with_progress


def generate_video(prompt: str, seconds: int = 4, model: str = "sora-2") -> str | None:
    def on_progress(status: str, progress: int) -> None:
        bar_len = 30
        filled = int(bar_len * progress / 100)
        bar = "#" * filled + "-" * (bar_len - filled)
        print(f"\r[{bar}] {progress}% | {status}", end="")

    print("Sending video generation request...")
    result = generate_video_with_progress(
        prompt,
        seconds=seconds,
        model=model,
        on_progress=on_progress,
    )
    print()

    if result["status"] != "completed":
        print(f"Generation failed: {result['error']}")
        return None

    print(f"Saved: {result['file_path']}")
    return result["file_path"]


if __name__ == "__main__":
    custom_prompt = (
        "A cinematic drone shot flying above a futuristic neon city at night, "
        "reflective wet streets, holographic billboards, light rain, "
        "volumetric fog, realistic lighting, smooth camera motion"
    )
    generate_video(custom_prompt, seconds=4, model="sora-2")
