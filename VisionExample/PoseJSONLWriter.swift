//
//  PoseJSONLWriter.swift
//  VisionExample
//
//  Created by Shao Hung on 27/02/2026.
//  Copyright © 2026 Google Inc. All rights reserved.
//

import Foundation
import MLKitPoseDetection
import MLKitPoseDetectionCommon

final class PoseJSONLWriter {
    private var frameIdx: Int = 0

    /// 將一個 pose 的 landmarks 寫成 JSONL 的一行
    /// - Parameters:
    ///   - pose: ML Kit pose result
    ///   - imageWidth/Height: 當前影像的寬高（用來後處理正規化座標）
    func logPoseFrame(pose: Pose,
                      imageWidth: Int,
                      imageHeight: Int) {
        frameIdx += 1
        let tsMs = Int64(Date().timeIntervalSince1970 * 1000)

        let landmarksPayload: [[String: Any]] = pose.landmarks.map { lm in
            let p = lm.position
            return [
                "type": poseLandmarkTypeName(lm.type),
                "x": Double(p.x),
                "y": Double(p.y),
                "z": Double(p.z),
                "inFrameLikelihood": Double(lm.inFrameLikelihood)
            ]
        }

        JSONLLogger.shared.log(
            event: "pose_landmarks",
            payload: [
                "ts_ms": tsMs,
                "frame_idx": frameIdx,
                "image_w": imageWidth,
                "image_h": imageHeight,
                "landmarks": landmarksPayload
            ]
        )
    }

    /// 讓輸出的 type 是穩定字串（後處理更方便）
    func poseLandmarkTypeName(_ t: PoseLandmarkType) -> String {
        switch t {
        case .nose: return "nose"
        case .leftEyeInner: return "leftEyeInner"
        case .leftEye: return "leftEye"
        case .leftEyeOuter: return "leftEyeOuter"
        case .rightEyeInner: return "rightEyeInner"
        case .rightEye: return "rightEye"
        case .rightEyeOuter: return "rightEyeOuter"
        case .leftEar: return "leftEar"
        case .rightEar: return "rightEar"
        case .mouthLeft: return "mouthLeft"
        case .mouthRight: return "mouthRight"
        case .leftShoulder: return "leftShoulder"
        case .rightShoulder: return "rightShoulder"
        case .leftElbow: return "leftElbow"
        case .rightElbow: return "rightElbow"
        case .leftWrist: return "leftWrist"
        case .rightWrist: return "rightWrist"
        case .leftPinkyFinger: return "leftPinkyFinger"
        case .rightPinkyFinger: return "rightPinkyFinger"
        case .leftIndexFinger: return "leftIndexFinger"
        case .rightIndexFinger: return "rightIndexFinger"
        case .leftThumb: return "leftThumb"
        case .rightThumb: return "rightThumb"
        case .leftHip: return "leftHip"
        case .rightHip: return "rightHip"
        case .leftKnee: return "leftKnee"
        case .rightKnee: return "rightKnee"
        case .leftAnkle: return "leftAnkle"
        case .rightAnkle: return "rightAnkle"
        case .leftHeel: return "leftHeel"
        case .rightHeel: return "rightHeel"
        case .leftToe: return "leftToe"
        case .rightToe: return "rightToe"
        default: return "unknown"
        }
    }
}
