
import os
import tempfile
from typing import List

from rayline_filter.video.ffmpeg import duration_seconds, make_segment, run
from rayline_filter.video.detect import detect_hit_times
from rayline_filter.video.ranges import merge_ranges, invert_ranges


def concat_segments(segment_paths: List[str], out_path: str) -> None:
    with tempfile.TemporaryDirectory() as td:
        lst = os.path.join(td, "list.txt")
        with open(lst, "w", encoding="utf-8") as f:
            for p in segment_paths:
                f.write(f"file '{p}'\n")

        run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                lst,
                "-c",
                "copy",
                out_path,
                "-y",
            ]
        )


def cut_video(
    input_path: str,
    output_path: str,
    fps: float,
    threshold: float,
    pad: float,
    merge_gap: float,
    min_bad_hits: int,
    dry_run: bool = False,
) -> None:
    if not os.path.exists(input_path):
        raise FileNotFoundError(input_path)

    dur = duration_seconds(input_path)

    with tempfile.TemporaryDirectory() as td:
        frames_dir = os.path.join(td, "frames")
        hit_times = detect_hit_times(
            video_path=input_path,
            frames_dir=frames_dir,
            fps=fps,
            threshold=threshold,
            min_bad_hits=min_bad_hits,
        )

        bad = merge_ranges(hit_times, pad=pad, merge_gap=merge_gap)
        safe = invert_ranges(bad, dur)


        if not bad:
          print("No NSFW segments detected. Copying original without re-encoding.")
          run(
              [
                  "ffmpeg",
                  "-hide_banner",
                  "-loglevel",
                  "error",
                  "-i",
                  input_path,
                  "-c",
                  "copy",
                  output_path,
                  "-y",
              ]
          )
          print(f"Saved: {output_path}")
          return


        print(
            f"Duration: {dur:.2f}s | hits(after min-bad-hits): {len(hit_times)} | bad ranges: {len(bad)} | safe ranges: {len(safe)}"
        )

        for s, e in bad[:10]:
            print(f"  BAD {s:.2f} - {e:.2f}")

        if dry_run:
          print(f"Dry run only. Would write: {output_path}")
          return

        if not safe:
            raise RuntimeError("No safe ranges left. Raise threshold or lower pad/min_bad_hits.")

        seg_paths: List[str] = []
        for idx, (s, e) in enumerate(safe):
            seg = os.path.join(td, f"seg_{idx:04d}.mp4")
            make_segment(input_path, s, e, seg)
            seg_paths.append(seg)

        concat_segments(seg_paths, output_path)

    print(f"Saved: {output_path}")

