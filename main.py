import sys
import threading
import time
import cv2
from PySide6.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget
from PySide6.QtGui import QImage, QPixmap, QPainter, QColor, QFont
from PySide6.QtCore import Qt  # Ensure Qt is imported
from module.sign_translator import initialize_translator, process_frame
from utils.history_log_utils import save_log



class SignLanguageApp(QMainWindow):
    def __init__(self, config_file_path):
        super().__init__()
        self.setWindowTitle("Sign Language Translator")

        # Initialize translator configuration
        self.config_file_path = config_file_path
        self.config = initialize_translator(config_file_path)
        self.log_entries = []
        self.start_time = time.time()
        self.time_freeze = time.time()
        self.sequence, self.letters, self.sentence, self.predictions = [], [], [], []

        # Create UI components
        self.video_label = QLabel("Video Feed")
        self.video_label.setAlignment(Qt.AlignCenter)

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.video_label)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # Video Capture
        self.cap = cv2.VideoCapture(0)
        self.running = True

        # Start the video processing thread
        self.video_thread = threading.Thread(target=self.run_real_time_recognition)
        self.video_thread.start()

    def run_real_time_recognition(self):
        """
        Run real-time sign recognition and update the GUI components.
        """
        import mediapipe as mp
        mp_holistic = mp.solutions.holistic

        with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
            while self.running and self.cap.isOpened():
                ret, frame = self.cap.read()
                if not ret:
                    break

                current_time = time.time()
                frame, self.log_entries, self.time_freeze = process_frame(
                    frame=frame,
                    holistic=holistic,
                    config=self.config,
                    letters=self.letters,
                    sequence=self.sequence,
                    sentence=self.sentence,
                    predictions=self.predictions,
                    log_entries=self.log_entries,
                    start_time=self.start_time,
                    time_freeze=self.time_freeze,
                    current_time=current_time,
                )

                # Update the video feed with subtitles
                self.update_video_feed_with_subtitles(frame, ' '.join(self.sentence))

    def update_video_feed_with_subtitles(self, frame, subtitle):
        """
        Overlay subtitles on the video frame and update the QLabel.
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

    def closeEvent(self, event):
        """
        Stop the video feed and save the log when the window is closed.
        """
        self.running = False
        self.cap.release()
        save_log(self.log_entries)
        cv2.destroyAllWindows()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SignLanguageApp("./config/eng/labels_eng.json")
    window.show()
    sys.exit(app.exec())
