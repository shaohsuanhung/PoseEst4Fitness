"""JSONL schema helpers for pose landmark export.

The exported format intentionally stays close to the user's iOS ML Kit logger:
- one JSON object per detected pose per frame
- event == "pose_landmarks"
- frame_idx, pose_idx, image_w, image_h
- landmarks[] with stable ML Kit-style landmark names
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional


# MediaPipe Pose landmark order is compatible with the common BlazePose 33-keypoint layout.
# Names are written in the same camelCase style as the original Swift ML Kit logger.
LANDMARK_NAMES: List[str] = [
    "nose",
    "leftEyeInner",
    "leftEye",
    "leftEyeOuter",
    "rightEyeInner",
    "rightEye",
    "rightEyeOuter",
    "leftEar",
    "rightEar",
    "mouthLeft",
    "mouthRight",
    "leftShoulder",
    "rightShoulder",
    "leftElbow",
    "rightElbow",
    "leftWrist",
    "rightWrist",
    "leftPinkyFinger",
    "rightPinkyFinger",
    "leftIndexFinger",
    "rightIndexFinger",
    "leftThumb",
    "rightThumb",
    "leftHip",
    "rightHip",
    "leftKnee",
    "rightKnee",
    "leftAnkle",
    "rightAnkle",
    "leftHeel",
    "rightHeel",
    "leftToe",
    "rightToe",
]


def utc_timestamp() -> str:
    """Return an ISO-8601 UTC timestamp, similar to Swift ISO8601DateFormatter."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def landmark_to_payload(index: int, landmark: Any, image_w: int, image_h: int) -> Dict[str, Any]:
    """Convert one MediaPipe landmark to the JSON structure used by the app.

    MediaPipe x/y are normalized. The exported x/y are pixel coordinates so the output
    is convenient for downstream plotting, while x_norm/y_norm preserve the raw values.
    """
    x_norm = float(landmark.x)
    y_norm = float(landmark.y)
    z_norm = float(landmark.z)
    x_px = x_norm * image_w
    y_px = y_norm * image_h

    visibility: Optional[float] = getattr(landmark, "visibility", None)
    presence: Optional[float] = getattr(landmark, "presence", None)

    # The original ML Kit field is called inFrameLikelihood. MediaPipe exposes visibility;
    # we map it here so old analysis code can keep reading the same key.
    likelihood = float(visibility) if visibility is not None else None

    payload: Dict[str, Any] = {
        "type": LANDMARK_NAMES[index] if index < len(LANDMARK_NAMES) else f"landmark_{index}",
        "x": x_px,
        "y": y_px,
        "z": z_norm,
        "position": {"x": x_px, "y": y_px, "z": z_norm},
        "x_norm": x_norm,
        "y_norm": y_norm,
        "z_norm": z_norm,
        "inFrameLikelihood": likelihood,
    }
    if visibility is not None:
        payload["visibility"] = float(visibility)
    if presence is not None:
        payload["presence"] = float(presence)
    return payload


def pose_frame_payload(
    *,
    frame_idx: int,
    pose_idx: int,
    ts_ms: int,
    image_w: int,
    image_h: int,
    source_video: str,
    landmarks: Iterable[Any],
) -> Dict[str, Any]:
    """Build one JSONL object for a detected pose."""
    return {
        "event": "pose_landmarks",
        "timestamp": utc_timestamp(),
        "ts_ms": int(ts_ms),
        "frame_idx": int(frame_idx),
        "pose_idx": int(pose_idx),
        "image_w": int(image_w),
        "image_h": int(image_h),
        "source_video": source_video,
        "landmarks": [
            landmark_to_payload(i, landmark, image_w=image_w, image_h=image_h)
            for i, landmark in enumerate(landmarks)
        ],
    }
