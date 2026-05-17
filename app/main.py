from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Optional

import cv2
from PySide6.QtCore import QObject, QThread, Qt, Signal, Slot
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QSpinBox,
    QDoubleSpinBox,
    QVBoxLayout,
    QWidget,
)

from .processing import ProcessConfig, ProcessResult, process_video


VIDEO_FILTER = "Video files (*.mp4 *.mov *.avi *.mkv *.m4v);;All files (*)"


class PoseWorker(QObject):
    progress = Signal(int, int, str)
    preview = Signal(object)
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, config: ProcessConfig) -> None:
        super().__init__()
        self.config = config
        self._cancelled = False

    @Slot()
    def run(self) -> None:
        try:
            result = process_video(
                self.config,
                progress_cb=lambda done, total, msg: self.progress.emit(done, total, msg),
                preview_cb=lambda frame: self.preview.emit(frame),
                cancel_check=lambda: self._cancelled,
            )
            self.finished.emit(result)
        except Exception as exc:  # noqa: BLE001 - show user-friendly GUI error
            self.failed.emit(str(exc))

    def cancel(self) -> None:
        self._cancelled = True


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Desktop Pose Landmark Detector")
        self.resize(1120, 760)

        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("Import a video file...")
        self.output_edit = QLineEdit(str(Path.cwd() / "outputs"))

        self.import_button = QPushButton("Import video")
        self.output_button = QPushButton("Choose output folder")
        self.run_button = QPushButton("Run landmark detection")
        self.cancel_button = QPushButton("Cancel")
        self.open_output_button = QPushButton("Open output folder")

        self.cancel_button.setEnabled(False)
        self.open_output_button.setEnabled(False)

        self.log_every_spin = QSpinBox()
        self.log_every_spin.setRange(1, 999)
        self.log_every_spin.setValue(1)
        self.log_every_spin.setToolTip("Write landmark JSONL every N frames. 1 means every detected frame.")

        self.model_complexity_combo = QComboBox()
        self.model_complexity_combo.addItems(["0 - fastest", "1 - balanced", "2 - most accurate"])
        self.model_complexity_combo.setCurrentIndex(1)

        self.det_conf_spin = QDoubleSpinBox()
        self.det_conf_spin.setRange(0.0, 1.0)
        self.det_conf_spin.setSingleStep(0.05)
        self.det_conf_spin.setValue(0.5)

        self.track_conf_spin = QDoubleSpinBox()
        self.track_conf_spin.setRange(0.0, 1.0)
        self.track_conf_spin.setSingleStep(0.05)
        self.track_conf_spin.setValue(0.5)

        self.preview_label = QLabel("Import a video to start")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setMinimumSize(720, 480)
        self.preview_label.setStyleSheet("border: 1px solid #888; background: #111; color: #ddd;")

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.status_label = QLabel("Ready")
        self.result_label = QLabel("")
        self.result_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.result_label.setWordWrap(True)

        self.thread: Optional[QThread] = None
        self.worker: Optional[PoseWorker] = None
        self.last_result: Optional[ProcessResult] = None

        self._build_layout()
        self._connect_signals()

    def _build_layout(self) -> None:
        input_row = QHBoxLayout()
        input_row.addWidget(self.input_edit, 1)
        input_row.addWidget(self.import_button)

        output_row = QHBoxLayout()
        output_row.addWidget(self.output_edit, 1)
        output_row.addWidget(self.output_button)

        form = QFormLayout()
        form.addRow("Input video", input_row)
        form.addRow("Output folder", output_row)
        form.addRow("JSONL logging", self.log_every_spin)
        form.addRow("Model complexity", self.model_complexity_combo)
        form.addRow("Detection confidence", self.det_conf_spin)
        form.addRow("Tracking confidence", self.track_conf_spin)

        settings_group = QGroupBox("Settings")
        settings_group.setLayout(form)

        button_row = QHBoxLayout()
        button_row.addWidget(self.run_button)
        button_row.addWidget(self.cancel_button)
        button_row.addWidget(self.open_output_button)

        left = QVBoxLayout()
        left.addWidget(settings_group)
        left.addLayout(button_row)
        left.addWidget(self.progress_bar)
        left.addWidget(self.status_label)
        left.addWidget(self.result_label)
        left.addStretch(1)

        root = QHBoxLayout()
        root.addLayout(left, 0)
        root.addWidget(self.preview_label, 1)

        widget = QWidget()
        widget.setLayout(root)
        self.setCentralWidget(widget)

    def _connect_signals(self) -> None:
        self.import_button.clicked.connect(self.import_video)
        self.output_button.clicked.connect(self.choose_output_folder)
        self.run_button.clicked.connect(self.start_processing)
        self.cancel_button.clicked.connect(self.cancel_processing)
        self.open_output_button.clicked.connect(self.open_output_folder)

    @Slot()
    def import_video(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Import video", str(Path.home()), VIDEO_FILTER)
        if not path:
            return
        self.input_edit.setText(path)
        if not self.output_edit.text().strip():
            self.output_edit.setText(str(Path(path).parent / "outputs"))
        self._show_first_frame(Path(path))
        self.status_label.setText("Video imported. Ready to process.")

    @Slot()
    def choose_output_folder(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Choose output folder", self.output_edit.text() or str(Path.cwd()))
        if path:
            self.output_edit.setText(path)

    @Slot()
    def start_processing(self) -> None:
        input_video = Path(self.input_edit.text().strip())
        output_dir = Path(self.output_edit.text().strip() or "outputs")

        if not input_video.exists():
            QMessageBox.warning(self, "Missing input video", "Please import a valid video file first.")
            return

        config = ProcessConfig(
            input_video=input_video,
            output_dir=output_dir,
            log_every_n_frames=self.log_every_spin.value(),
            model_complexity=self.model_complexity_combo.currentIndex(),
            min_detection_confidence=self.det_conf_spin.value(),
            min_tracking_confidence=self.track_conf_spin.value(),
            preview_every_n_frames=10,
        )

        self.progress_bar.setValue(0)
        self.result_label.setText("")
        self.run_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.open_output_button.setEnabled(False)
        self.status_label.setText("Starting...")

        self.thread = QThread()
        self.worker = PoseWorker(config)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.progress.connect(self.on_progress)
        self.worker.preview.connect(self.on_preview)
        self.worker.finished.connect(self.on_finished)
        self.worker.failed.connect(self.on_failed)
        self.worker.finished.connect(self.thread.quit)
        self.worker.failed.connect(self.thread.quit)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.start()

    @Slot()
    def cancel_processing(self) -> None:
        if self.worker:
            self.worker.cancel()
            self.status_label.setText("Cancelling...")
            self.cancel_button.setEnabled(False)

    @Slot(int, int, str)
    def on_progress(self, done: int, total: int, message: str) -> None:
        if total > 0:
            self.progress_bar.setValue(min(100, int(done * 100 / total)))
        else:
            self.progress_bar.setValue(0)
        self.status_label.setText(message)

    @Slot(object)
    def on_preview(self, frame_bgr: object) -> None:
        self._set_preview_frame(frame_bgr)

    @Slot(object)
    def on_finished(self, result: ProcessResult) -> None:
        self.last_result = result
        self.run_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        self.open_output_button.setEnabled(True)
        self.progress_bar.setValue(100)
        self.status_label.setText("Finished")
        self.result_label.setText(
            "Output video:\n"
            f"{result.output_video}\n\n"
            "Output JSONL:\n"
            f"{result.output_jsonl}\n\n"
            f"Processed frames: {result.written_frames}\n"
            f"Detected pose JSONL lines: {result.detected_pose_lines}"
        )

    @Slot(str)
    def on_failed(self, message: str) -> None:
        self.run_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        self.status_label.setText("Failed")
        QMessageBox.critical(self, "Processing failed", message)

    @Slot()
    def open_output_folder(self) -> None:
        folder = Path(self.output_edit.text().strip() or "outputs").resolve()
        folder.mkdir(parents=True, exist_ok=True)
        if sys.platform == "darwin":
            os.system(f"open '{folder}'")
        elif os.name == "nt":
            os.startfile(str(folder))  # type: ignore[attr-defined]
        else:
            os.system(f"xdg-open '{folder}'")

    def _show_first_frame(self, path: Path) -> None:
        cap = cv2.VideoCapture(str(path))
        ok, frame = cap.read()
        cap.release()
        if ok:
            self._set_preview_frame(frame)

    def _set_preview_frame(self, frame_bgr: object) -> None:
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        h, w, channels = rgb.shape
        bytes_per_line = channels * w
        image = QImage(rgb.data, w, h, bytes_per_line, QImage.Format_RGB888).copy()
        pixmap = QPixmap.fromImage(image)
        scaled = pixmap.scaled(
            self.preview_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        self.preview_label.setPixmap(scaled)

    def closeEvent(self, event) -> None:  # noqa: N802 - Qt naming convention
        if self.worker:
            self.worker.cancel()
        event.accept()


def main() -> None:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
