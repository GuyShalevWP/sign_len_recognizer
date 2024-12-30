import sys
import cv2
import numpy as np

from pathlib import Path
from typing import List

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QFileDialog,
    QLabel,
    QMessageBox,
)

from utils.vision_utils import VisionUtils


def extract_landmarks_from_videos(video_paths: List[str], output_dir: str = "landmarks_output"):
    """
    Extract Mediapipe landmarks (pose, face, hands) from each frame of each video.
    Saves them as .npy files (one per frame) in a subfolder named after the video.
    Now uses pathlib instead of os.
    """
    # Convert output_dir to a Path and create it if it doesn't exist
    output_dir_path = Path(output_dir)
    output_dir_path.mkdir(parents=True, exist_ok=True)

    vision_utils = VisionUtils()
    holistic_model = vision_utils.get_holistic_model()

    for video_str in video_paths:
        # Convert the video path to a pathlib Path
        video_path = Path(video_str)
        print(f"Processing video: {video_path}")

        # Create a subfolder named after the video (stem = filename without extension)
        video_output_path = output_dir_path / video_path.stem
        video_output_path.mkdir(parents=True, exist_ok=True)

        # OpenCV usually needs a string path
        cap = cv2.VideoCapture(str(video_path))
        frame_index = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            results = vision_utils.mediapipe_detection(frame, holistic_model)
            keypoints = vision_utils.extract_keypoints(results)

            frame_output_filename = f"{frame_index}.npy"
            frame_output_path = video_output_path / frame_output_filename
            # np.save requires a string or file-like
            np.save(str(frame_output_path), keypoints)

            frame_index += 1

        cap.release()
        print(f"Extracted {frame_index} frames for {video_path.stem}.")

    holistic_model.close()
    print("All videos processed.")


class DropArea(QWidget):
    """
    A dedicated drop area widget.  
    It displays a vertical list of file entries (label + 'X' button).
    Emits a fileDropped signal when new files are dropped.
    """
    fileDropped = Signal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)

        # Main layout for the drop area
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 10, 10)

        # Optional styling to make it visually clear
        self.setStyleSheet("border: 2px dashed #aaa;")

        # An instructional label at the top
        self.label = QLabel("Drag and drop video files here")
        self.label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(self.label)

        # A layout that will hold each "row" (video file + remove button)
        self.files_layout = QVBoxLayout()
        self.main_layout.addLayout(self.files_layout)

    def dragEnterEvent(self, event):
        """Called when the drag enters the widget."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        """Called repeatedly while the drag hovers in the widget."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        """Called when the user drops files onto this widget."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            dropped_files = []
            for url in event.mimeData().urls():
                file_path = url.toLocalFile()
                dropped_files.append(file_path)
            self.fileDropped.emit(dropped_files)
        else:
            event.ignore()

    def addFileRow(self, file_path: str, remove_callback):
        """
        Create a horizontal row showing the file path plus an 'X' button
        to remove it. `remove_callback` is a function that tells the main GUI
        how to remove the file from its internal list as well.
        """
        row_widget = QWidget()
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(0, 0, 0, 0)

        path_label = QLabel(file_path)
        remove_button = QPushButton("X")
        remove_button.setFixedWidth(30)

        def on_remove():
            # Remove the row widget from the layout
            self.files_layout.removeWidget(row_widget)
            row_widget.deleteLater()
            # Call the callback to remove from the main list
            remove_callback(file_path)

        remove_button.clicked.connect(on_remove)

        row_layout.addWidget(path_label)
        row_layout.addWidget(remove_button)
        self.files_layout.addWidget(row_widget)


class LandmarkExtractorGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Landmark Extractor")
        self.setGeometry(200, 200, 600, 400)

        # Will store the video file paths
        self.video_paths: List[str] = []

        # Central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Info label
        self.info_label = QLabel(
            "Use the area below to drag and drop video files,\n"
            "or click 'Choose Files' to select from your computer."
        )
        self.info_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.info_label)

        # Our custom drop area
        self.drop_area = DropArea()
        # When files are dropped, handleFileDrop is called
        self.drop_area.fileDropped.connect(self.handleFileDrop)
        main_layout.addWidget(self.drop_area)

        # Layout for buttons: Choose Files + Extract
        button_layout = QHBoxLayout()
        main_layout.addLayout(button_layout)

        self.choose_files_button = QPushButton("Choose Files")
        self.choose_files_button.clicked.connect(self.choose_files)
        button_layout.addWidget(self.choose_files_button)

        self.extract_button = QPushButton("Extract Landmarks")
        self.extract_button.clicked.connect(self.extract_landmarks)
        button_layout.addWidget(self.extract_button)

    def handleFileDrop(self, file_paths: List[str]):
        """
        Triggered when files are dropped onto the drop area.
        Filters out non-video files and adds them to the list if not already present.
        """
        for file_str in file_paths:
            ext = Path(file_str).suffix.lower()
            if ext in [".mp4", ".avi", ".mov", ".mkv"]:
                self.addVideoPath(file_str)
            else:
                print(f"Ignored file (not recognized as video): {file_str}")

    def addVideoPath(self, file_path: str):
        """Add the file path to our list and create a row in the drop area."""
        if file_path not in self.video_paths:
            self.video_paths.append(file_path)
            # Create a row in the drop area with an 'X' button
            self.drop_area.addFileRow(file_path, remove_callback=self.removeVideoPath)

    def removeVideoPath(self, file_path: str):
        """Remove the file path from our internal list."""
        if file_path in self.video_paths:
            self.video_paths.remove(file_path)

    def choose_files(self):
        """Open a file dialog to select one or more video files."""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Video Files",
            "",
            "Video Files (*.mp4 *.avi *.mov *.mkv);;All Files (*)"
        )
        if files:
            for f in files:
                self.addVideoPath(f)

    def extract_landmarks(self):
        """Call the extraction function on all selected video files."""
        if not self.video_paths:
            QMessageBox.warning(self, "No Videos", "No videos have been selected.")
            return

        extract_landmarks_from_videos(self.video_paths)
        QMessageBox.information(self, "Done", "Landmarks extracted and saved!")


def main():
    app = QApplication(sys.argv)
    window = LandmarkExtractorGUI()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
