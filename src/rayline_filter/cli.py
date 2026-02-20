import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")  # hide TF INFO logs

import argparse
from rayline_filter.video.cut import cut_video


def main() -> None:
    parser = argparse.ArgumentParser(prog="rayline-filter")
    sub = parser.add_subparsers(dest="cmd", required=True)

    cut = sub.add_parser("cut", help="Detect NSFW and cut flagged segments out of a video.")
    cut.add_argument("input", help="Input video path (.mp4, .mkv, ...)")
    cut.add_argument("-o", "--output", default="clean.mp4", help="Output MP4 path")
    cut.add_argument("--fps", type=float, default=2.0, help="Sampling rate for detection (frames/sec)")
    cut.add_argument("--threshold", type=float, default=0.75, help="NSFW probability threshold")
    cut.add_argument("--pad", type=float, default=0.40, help="Seconds padding around a hit")
    cut.add_argument("--merge-gap", type=float, default=0.50, help="Merge bad ranges within this gap (sec)")
    cut.add_argument("--min-bad-hits", type=int, default=2, help="Require N consecutive hits to flag")
    cut.add_argument("--dry-run", action="store_true", help="Only report detected ranges.")

    args = parser.parse_args()

    if args.cmd == "cut":
        cut_video(
            input_path=args.input,
            output_path=args.output,
            fps=args.fps,
            threshold=args.threshold,
            pad=args.pad,
            merge_gap=args.merge_gap,
            min_bad_hits=args.min_bad_hits,
        )


