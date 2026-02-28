//
//  JSONLLogger.swift
//  VisionExample
//
//  Created by Shao Hung on 27/02/2026.
//  Copyright © 2026 Google Inc. All rights reserved.
//

import Foundation

final class JSONLLogger {
    static let shared = JSONLLogger(fileName: "pose_landmarks.jsonl")

    private let fileURL: URL
    private let queue = DispatchQueue(label: "jsonl.logger.queue")

    init(fileName: String) {
        let docs = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask).first!
        self.fileURL = docs.appendingPathComponent(fileName)
    }

    func log(event: String,
             timestamp: Date = Date(),
             payload: [String: Any] = [:]) {
        queue.async {
            var obj = payload
            obj["event"] = event
            obj["timestamp"] = ISO8601DateFormatter().string(from: timestamp)

            do {
                let data = try JSONSerialization.data(withJSONObject: obj, options: [])
                try self.appendLine(data)
            } catch {
                print("JSONLLogger error:", error)
            }
        }
    }

    func flushSync() { queue.sync { } }

    func currentFileURL() -> URL { fileURL }

    private func appendLine(_ jsonData: Data) throws {
        var line = jsonData
        line.append(0x0A) // '\n'

        if FileManager.default.fileExists(atPath: fileURL.path) {
            let fh = try FileHandle(forWritingTo: fileURL)
            try fh.seekToEnd()
            try fh.write(contentsOf: line)
            try fh.close()
        } else {
            try line.write(to: fileURL, options: .atomic)
        }
    }
}
