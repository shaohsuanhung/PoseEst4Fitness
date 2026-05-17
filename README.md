
## Install with Conda

```bash
conda env create -f environment.yml
conda activate pose-desktop-gui
python main.py
```

If you prefer to create the environment manually:

```bash
conda create -n pose-desktop-gui python=3.11 pip -y
conda activate pose-desktop-gui
python -m pip install -r requirements.txt
python main.py
```

# Desktop Pose Landmark Detector

這是一個由你原本的 iOS / ML Kit pose detection 專案改寫而來的桌面版範例。原本 iOS app 的主要流程是：

1. 從相機 frame 取得影像。
2. 使用 ML Kit PoseDetector 偵測人體 landmarks。
3. 將 landmarks 寫成 `pose_landmarks.jsonl`。
4. 在畫面上疊加 skeleton overlay。

桌面版改成：

1. 用 GUI 匯入影片。
2. 使用 MediaPipe Pose 對每一個 video frame 做 pose landmark detection。
3. 輸出有 skeleton overlay 的影片。
4. 輸出與原本 iOS logger 相近格式的 JSONL 檔案。

---

## 專案結構

```text
pose_desktop_gui/
├── app/
│   ├── main.py          # PySide6 GUI
│   ├── processing.py    # video processing + pose detection 核心
│   ├── schema.py        # JSONL schema 與 landmark name mapping
│   └── cli.py           # command-line 版本，方便 batch / HPC 使用
├── main.py              # GUI entry point
├── process_video.py     # CLI entry point
├── requirements.txt
├── pyproject.toml
├── run_app.sh
└── run_app.bat
```

---

## 安裝

```
cd Pose4Fitness

conda env create -f environment.yml
conda activate pose-desktop-gui
```
---

## 啟動 GUI

```bash
python main.py
```

或：

```bash
python -m app.main
```

操作流程：

1. 按 **Import video** 選擇影片。
2. 選擇輸出資料夾。
3. 調整參數：
   - `JSONL logging`: 每幾個 frame 寫一次 landmarks。`1` 表示每個有偵測到 pose 的 frame 都寫。
   - `Model complexity`: `0` 較快，`1` 平衡，`2` 較精細但較慢。
   - `Detection confidence`: pose 偵測門檻。
   - `Tracking confidence`: 影片追蹤門檻。
4. 按 **Run landmark detection**。

完成後會輸出：

```text
<video_name>_landmarked.mp4
<video_name>_pose_landmarks.jsonl
```

---

## Command-line 用法

不開 GUI、直接處理影片：

```bash
python process_video.py /path/to/input_video.mp4 --output-dir outputs --log-every 1
```

其他參數：

```bash
python process_video.py input.mp4 \
  --output-dir outputs \
  --log-every 1 \
  --model-complexity 1 \
  --min-detection-confidence 0.5 \
  --min-tracking-confidence 0.5
```

---

## JSONL 輸出格式

每一行是一個 JSON object。格式保留你原本 Swift / ML Kit logger 的主要欄位：

```json
{
  "event": "pose_landmarks",
  "timestamp": "2026-05-17T10:00:00.000Z",
  "ts_ms": 33,
  "frame_idx": 2,
  "pose_idx": 0,
  "image_w": 1920,
  "image_h": 1080,
  "source_video": "/path/to/input.mp4",
  "landmarks": [
    {
      "type": "nose",
      "x": 950.2,
      "y": 210.4,
      "z": -0.18,
      "position": {"x": 950.2, "y": 210.4, "z": -0.18},
      "x_norm": 0.495,
      "y_norm": 0.195,
      "z_norm": -0.18,
      "inFrameLikelihood": 0.99,
      "visibility": 0.99
    }
  ]
}
```

注意：

- `x`, `y` 是 pixel 座標，方便後處理與畫圖。
- `x_norm`, `y_norm`, `z_norm` 是 MediaPipe 原始 normalized 值。
- `inFrameLikelihood` 是為了相容你原本 ML Kit JSONL pipeline；桌面版用 MediaPipe 的 `visibility` 映射到這個欄位。
- `ts_ms` 是影片時間軸上的 timestamp，不是電腦現在時間。

---

## 與原 iOS 版本的主要差異

| 原本 iOS 版本 | 桌面版 |
|---|---|
| UIKit / Storyboard | PySide6 GUI |
| AVCapture live camera | Import video file |
| ML Kit PoseDetector | MediaPipe Pose |
| JSONLLogger.swift | Python JSONL writer |
| 即時相機 overlay | 輸出 overlay video |
| iPhone document folder | 使用者指定 output folder |

---

## 後續可擴充方向

1. 加入 batch import，多支影片一次處理。
2. 加入 frame range，只處理指定時間段。
3. 輸出 CSV / Parquet，方便 pandas 分析。
4. 增加多人 pose 模型或切換到 MediaPipe Tasks Pose Landmarker。
5. 加入角度計算，例如 shoulder / elbow / knee angle，直接輸出 coaching features。
