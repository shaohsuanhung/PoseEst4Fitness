"""Video pose processing engine.

This module contains no GUI code. It can be reused from the Qt desktop app or from
command-line scripts.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional, Tuple

import cv2
import mediapipe as mp

from .schema import pose_frame_payload


ProgressCallback = Callable[[int, int, str], None]
PreviewCallback = Callable[[object], None]


@dataclass(frozen=True)
class ProcessResult:
    output_video: Path
    output_jsonl: Path
    total_frames: int
    written_frames: int
    detected_pose_lines: int


@dataclass(frozen=True)
class ProcessConfig:
    input_video: Path
    output_dir: Path
    log_every_n_frames: int = 1
    model_complexity: int = 1
    min_detection_confidence: float = 0.5
    min_tracking_confidence: float = 0.5
    preview_every_n_frames: int = 10


def _safe_video_name(path: Path) -> str:
    return path.stem.replace(" ", "_")


def _open_video(input_video: Path) -> cv2.VideoCapture:
    cap = cv2.VideoCapture(str(input_video))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {input_video}")
    return cap


def _make_writer(output_path: Path, fps: float, frame_size: Tuple[int, int]) -> cv2.VideoWriter:
    fps = fps if fps and fps > 0 else 30.0
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, frame_size)
    if not writer.isOpened():
        raise RuntimeError(f"Cannot create output video: {output_path}")
    return writer


def process_video(
    config: ProcessConfig,
    progress_cb: Optional[ProgressCallback] = None,
    preview_cb: Optional[PreviewCallback] = None,
    cancel_check: Optional[Callable[[], bool]] = None,
) -> ProcessResult:
    """Run MediaPipe pose detection on a video.

    Outputs:
    - <video_name>_landmarked.mp4: input video with skeleton overlay
    - <video_name>_pose_landmarks.jsonl: one JSON line per detected pose frame
    """
    input_video = Path(config.input_video).expanduser().resolve()
    output_dir = Path(config.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    if not input_video.exists():
        raise FileNotFoundError(f"Input video does not exist: {input_video}")

    base = _safe_video_name(input_video)
    output_video = output_dir / f"{base}_landmarked.mp4"
    output_jsonl = output_dir / f"{base}_pose_landmarks.jsonl"

    cap = _open_video(input_video)
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

    if width <= 0 or height <= 0:
        cap.release()
        raise RuntimeError("Video has invalid width/height.")

    writer = _make_writer(output_video, fps=fps, frame_size=(width, height))

    mp_pose = mp.solutions.pose
    mp_drawing = mp.solutions.drawing_utils
    mp_drawing_styles = mp.solutions.drawing_styles

    frame_idx = 0
    written_frames = 0
    detected_pose_lines = 0
    log_every = max(1, int(config.log_every_n_frames))
    preview_every = max(1, int(config.preview_every_n_frames))

    try:
        with output_jsonl.open("w", encoding="utf-8") as jsonl_file, mp_pose.Pose(
            static_image_mode=False,
            model_complexity=int(config.model_complexity),
            smooth_landmarks=True,
            enable_segmentation=False,
            min_detection_confidence=float(config.min_detection_confidence),
            min_tracking_confidence=float(config.min_tracking_confidence),
        ) as pose_detector:
            while True:
                if cancel_check is not None and cancel_check():
                    if progress_cb:
                        progress_cb(frame_idx, total_frames, "Cancelled")
                    break

                ok, frame_bgr = cap.read()
                if not ok:
                    break

                frame_idx += 1
                rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
                rgb.flags.writeable = False
                results = pose_detector.process(rgb)
                rgb.flags.writeable = True

                if results.pose_landmarks:
                    mp_drawing.draw_landmarks(
                        frame_bgr,
                        results.pose_landmarks,
                        mp_pose.POSE_CONNECTIONS,
                        landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style(),
                    )

                    if frame_idx % log_every == 0:
                        ts_ms = int(round((frame_idx - 1) * 1000.0 / fps)) if fps else 0
                        payload = pose_frame_payload(
                            frame_idx=frame_idx,
                            pose_idx=0,
                            ts_ms=ts_ms,
                            image_w=width,
                            image_h=height,
                            source_video=str(input_video),
                            landmarks=results.pose_landmarks.landmark,
                        )
                        jsonl_file.write(json.dumps(payload, ensure_ascii=False) + "\n")
                        detected_pose_lines += 1

                writer.write(frame_bgr)
                written_frames += 1

                if preview_cb and (frame_idx == 1 or frame_idx % preview_every == 0):
                    preview_cb(frame_bgr.copy())

                if progress_cb and (frame_idx == 1 or frame_idx % 5 == 0):
                    progress_cb(frame_idx, total_frames, f"Processing frame {frame_idx}/{total_frames or '?'}")

    finally:
        cap.release()
        writer.release()

    if progress_cb:
        progress_cb(frame_idx, total_frames, "Done")

    return ProcessResult(
        output_video=output_video,
        output_jsonl=output_jsonl,
        total_frames=total_frames,
        written_frames=written_frames,
        detected_pose_lines=detected_pose_lines,
    )
