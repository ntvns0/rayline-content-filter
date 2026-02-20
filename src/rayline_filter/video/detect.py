import os
from typing import List

from PIL import Image
import opennsfw2

from rayline_filter.video.ffmpeg import extract_sampled_frames


def detect_hit_times(
    video_path: str,
    frames_dir: str,
    fps: float,
    threshold: float,
    min_bad_hits: int,
) -> List[float]:
    extract_sampled_frames(video_path, frames_dir, fps)

    frame_files = sorted(
        f for f in os.listdir(frames_dir) if f.startswith("frame_") and f.endswith(".jpg")
    )
    if not frame_files:
        raise RuntimeError("No frames extracted. Is ffmpeg able to decode the input?")

    step = 1.0 / fps
    hit_times: List[float] = []
    streak = 0

    for i, fn in enumerate(frame_files):
        t = i * step
        frame_path = os.path.join(frames_dir, fn)

        img = Image.open(frame_path).convert("RGB")
        score = float(opennsfw2.predict_image(img))  # NSFW probability

        if score >= threshold:
            streak += 1
            if streak >= max(1, min_bad_hits):
                hit_times.append(t)
        else:
            streak = 0

    return hit_times
