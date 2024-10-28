"""This file is about managing the sign language page"""
from PySide6.QtWidgets import QLabel, QWidget
from PySide6.QtCore import QTimer
from PySide6.QtGui import QImage, QPixmap
import cv2
from modules.inference_classifier import GestureRecognizer  # Adjust the import path as needed

class RecognizePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        # Gesture Recognizer instance
        self.recognizer = GestureRecognizer()

        # QLabel for video display
        self.video_label = QLabel(self)
        self.video_label.setGeometry(125, 100, 800, 600)
        self.video_label.setStyleSheet("background-color: black;")

        # Timer for video frame updates
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_video_frame)
        self.timer.start(30)

    def start_recognition(self):
        """Start the camera feed by initializing GestureRecognizer and starting the timer."""
        self.timer.start(30)  

    def stop_recognition(self):
        """Stop the timer and release the camera resources."""
        self.timer.stop()

    def update_video_frame(self):
        """Fetch the next video frame from the recognizer and display it."""
        frame = self.recognizer.get_frame()
        if frame is not None:
            # Resize the frame to fit the label's size
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            height, width = self.video_label.height(), self.video_label.width()
            resized_frame = cv2.resize(frame_rgb, (width, height))  # Resize to label's dimensions

            # Convert to QImage and set it to the QLabel
            bytes_per_line = 3 * width  # RGB has 3 channels
            qimg = QImage(resized_frame.data, width, height, bytes_per_line, QImage.Format_RGB888)
            self.video_label.setPixmap(QPixmap.fromImage(qimg))
