from __future__ import annotations

import argparse
from pathlib import Path

from .processing import ProcessConfig, process_video


def main() -> None:
    parser = argparse.ArgumentParser(description="Run pose landmark detection on an imported video.")
    parser.add_argument("input_video", type=Path, help="Path to input video")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"), help="Output directory")
    parser.add_argument("--log-every", type=int, default=1, help="Write JSONL every N frames")
    parser.add_argument("--model-complexity", type=int, default=1, choices=[0, 1, 2])
    parser.add_argument("--min-detection-confidence", type=float, default=0.5)
    parser.add_argument("--min-tracking-confidence", type=float, default=0.5)
    args = parser.parse_args()

    def progress(done: int, total: int, message: str) -> None:
        print(f"[{done}/{total or '?'}] {message}", flush=True)

    result = process_video(
        ProcessConfig(
            input_video=args.input_video,
            output_dir=args.output_dir,
            log_every_n_frames=args.log_every,
            model_complexity=args.model_complexity,
            min_detection_confidence=args.min_detection_confidence,
            min_tracking_confidence=args.min_tracking_confidence,
        ),
        progress_cb=progress,
    )
    print("\nFinished")
    print(f"Output video: {result.output_video}")
    print(f"Output JSONL: {result.output_jsonl}")
    print(f"Detected pose JSONL lines: {result.detected_pose_lines}")


if __name__ == "__main__":
    main()
