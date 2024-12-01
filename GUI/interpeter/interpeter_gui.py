"""Main GUI application for real-time sign language translation."""

import threading
import cv2
import numpy as np
from PySide6.QtWidgets import QMainWindow, QLabel, QVBoxLayout, QWidget
from PySide6.QtGui import QImage, QPixmap, QPainter, QColor, QFont
from PySide6.QtCore import Qt

from module.interpreter.sign_translator import SignRecognition

class SignLanguageApp(QMainWindow):
    def __init__(self, config_file_path: str) -> None:
        """
        Initialize the SignLanguageApp.

        Parameters
        ----------
        config_file_path: Path to the configuration file containing the model and action details.
        """
        super().__init__()
        self.setWindowTitle("Sign Language Translator")

        # Initialize sign recognition logic
        self.recognition = SignRecognition(config_file_path)

        # Create UI components
        self.video_label = QLabel("Video Feed")
        self.video_label.setAlignment(Qt.AlignCenter)

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.video_label)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # Start the video processing thread
        self.running: bool = True
        self.video_thread = threading.Thread(target=self.run_video_feed)
        self.video_thread.start()

    def run_video_feed(self) -> None:
        """
        Continuously process video feed and update the GUI with processed frames and subtitles.

        This method runs in a separate thread to avoid blocking the GUI.
        """
        while self.running:
            frame, subtitle = self.recognition.process_next_frame()
            if frame is not None:
                self.update_video_feed_with_subtitles(frame, subtitle)

    def update_video_feed_with_subtitles(self, frame: np.ndarray, subtitle: str) -> None:
        """
        Overlay subtitles on the video frame and update the QLabel.

        Parameters
        ----------
        frame: The processed video frame to display in the GUI.
        subtitle: The text subtitle to overlay on the video frame.
        """
        # Convert the frame to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)

        # Use QPainter to draw subtitles onto the QImage
        painter = QPainter()
        painter.begin(qt_image)
        painter.setFont(QFont("Arial", 20))
        painter.setPen(QColor("white"))
        painter.setBrush(QColor("black"))

        # Draw the subtitle text at the bottom of the frame
        text_rect = qt_image.rect()
        text_rect.setTop(text_rect.bottom() - 50)  # Adjust position
        painter.drawText(text_rect, Qt.AlignCenter, subtitle)
        painter.end()

        # Convert the QImage to QPixmap and display it
        pixmap = QPixmap.fromImage(qt_image)
        self.video_label.setPixmap(pixmap)

    def closeEvent(self, event) -> None:
        """
        Handle the window close event to clean up resources.

        This method ensures the video processing thread is stopped and
        resources from SignRecognition are released.

        Parameters
        ----------
        event: The close event triggered by the user or system.
        """
        self.running = False
        self.video_thread.join()
        self.recognition.release_resources()
        event.accept()

