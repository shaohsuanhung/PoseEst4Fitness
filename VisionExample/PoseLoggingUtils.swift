//
//  PoseLoggingUtils.swift
//  VisionExample
//
//  Created by Shao Hung on 27/02/2026.
//  Copyright © 2026 Google Inc. All rights reserved.
//

import MLKitPoseDetectionCommon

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
