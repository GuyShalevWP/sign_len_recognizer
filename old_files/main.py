import os
import sys
import cv2
import numpy as np
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QLineEdit, QPushButton, 
    QVBoxLayout, QHBoxLayout, QMessageBox
)
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QImage, QPixmap

from config.config_utils import ConfigManager, Config
from utils.logging_utils import setup_logger
from module.model_trainer import train_model
from utils.vision_utils import VisionUtils
from utils.examples_utils import ExampleManager

logger = setup_logger(__name__)

class SignTrainerWindow(QMainWindow):
    def __init__(self, config_file_path: str):
        super().__init__()
        self.config_manager = ConfigManager(config_file_path)
        self.config: Config = self.config_manager.load_config()

        if self.config.rtl:
            self.setLayoutDirection(Qt.RightToLeft)
        else:
            self.setLayoutDirection(Qt.LeftToRight)

        self.vision = VisionUtils()
        self.holistic = self.vision.get_holistic_model(
            min_detection_confidence=0.3,
            min_tracking_confidence=0.3
        )

        self.draw_landmarks_enabled = True  # Initially ON

        self.current_label_name = None
        self.example_image = None
        self.capturing = False
        self.countdown_active = False
        self.countdown_value = 0

        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)

        self.landmarks_dir = self.config.landmarks_file_path  # Directory to save landmarks
        self.num_sequences = 30
        self.sequence_length = 30
        self.sequence_counter = 0
        self.frame_counter = 0

        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()

        self.instruction_label = QLabel("Enter the sign and click 'Add Sign'")
        self.instruction_label.setAlignment(Qt.AlignCenter)

        input_layout = QHBoxLayout()
        self.sign_input = QLineEdit()
        self.sign_input.setPlaceholderText("Enter letter/number/word")
        self.add_sign_btn = QPushButton("Add Sign")
        self.add_sign_btn.clicked.connect(self.on_add_sign_clicked)

        # Toggle button for landmarks
        self.toggle_landmarks_btn = QPushButton("Toggle Landmarks")
        self.toggle_landmarks_btn.clicked.connect(self.toggle_draw_landmarks)

        input_layout.addWidget(self.sign_input)
        input_layout.addWidget(self.add_sign_btn)
        input_layout.addWidget(self.toggle_landmarks_btn)

        self.camera_label = QLabel()
        self.camera_label.setAlignment(Qt.AlignCenter)

        # Add a QLabel for sequence status display
        self.frame_count_label = QLabel("")
        self.frame_count_label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.instruction_label)
        layout.addLayout(input_layout)
        layout.addWidget(self.camera_label)
        layout.addWidget(self.frame_count_label)  # Add the sequence status label

        central_widget.setLayout(layout)
        self.setWindowTitle("Sign Trainer")
        self.resize(800, 600)

    def toggle_draw_landmarks(self):
        self.draw_landmarks_enabled = not self.draw_landmarks_enabled
        state = "ON" if self.draw_landmarks_enabled else "OFF"
        self.show_instructions(f"Styled landmarks: {state}")

    def show_instructions(self, text: str):
        self.instruction_label.setText(text)

    def start_camera(self):
        if self.cap and self.cap.isOpened():
            self.cap.release()

        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            QMessageBox.critical(self, "Error", "Unable to access the webcam.")
            return
        self.timer.start(30)

    def update_frame(self):
        if not (self.cap and self.cap.isOpened()):
            return
        ret, frame = self.cap.read()
        if not ret:
            self.show_instructions("Unable to read frame from webcam.")
            return

        # Run mediapipe detection
        results = self.vision.mediapipe_detection(frame, self.holistic)

        # If toggle ON, draw landmarks
        if self.draw_landmarks_enabled and results is not None:
            self.vision.draw_styled_landmarks(frame, results)

        # If we have an example image, overlay it
        if self.example_image is not None:
            ExampleManager().overlay_example_sign(frame, self.example_image)

        # Capture frames if in collection mode
        if self.capturing:
            self.collect_keypoints(results)

        # Convert to QImage for display
        display_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = display_image.shape
        bytes_per_line = ch * w
        qt_image = QImage(display_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        self.camera_label.setPixmap(QPixmap.fromImage(qt_image))

    def collect_keypoints(self, results):
        sequence_dir = os.path.join(self.landmarks_dir, self.current_label_name, str(self.sequence_counter))
        os.makedirs(sequence_dir, exist_ok=True)

        # Save keypoints for the current frame
        keypoints = self.vision.extract_keypoints(results)
        npy_path = os.path.join(sequence_dir, f"{self.frame_counter}.npy")
        np.save(npy_path, np.array(keypoints))

        self.frame_counter += 1

        # Update the QLabel to show current frame and remaining sequences
        self.frame_count_label.setText(
            f"Sequence {self.sequence_counter + 1}/{self.num_sequences}, Frame {self.frame_counter}/{self.sequence_length}"
        )

        # Check if sequence is complete
        if self.frame_counter >= self.sequence_length:
            self.frame_counter = 0
            self.sequence_counter += 1
            self.capturing = False
            if self.sequence_counter < self.num_sequences:
                self.start_countdown("Next sequence in", 3)
            else:
                self.frame_count_label.setText("Collecting Completed")
                self.ask_add_more_signs()

    def start_countdown(self, text, seconds):
        self.countdown_active = True
        self.countdown_value = seconds
        self.show_instructions(f"{text} {self.countdown_value}")
        QTimer.singleShot(1000, lambda: self.update_countdown(text))

    def update_countdown(self, text):
        self.countdown_value -= 1
        if self.countdown_value > 0:
            self.show_instructions(f"{text} {self.countdown_value}")
            QTimer.singleShot(1000, lambda: self.update_countdown(text))
        else:
            self.countdown_active = False
            self.capturing = True
            self.show_instructions(f"Collecting data for {self.current_label_name}...")

    def on_add_sign_clicked(self):
        label_input = self.sign_input.text().strip().upper()
        if not label_input:
            QMessageBox.warning(self, "Warning", "Please enter a valid sign.")
            return

        if label_input in self.config.sign_dict.values():
            self.current_label_index = [k for k, v in self.config.sign_dict.items() if v == label_input][0]
        else:
            self.current_label_index = max(self.config.sign_dict.keys(), default=-1) + 1
            self.config.sign_dict[self.current_label_index] = label_input

        self.current_label_name = label_input
        self.config_manager.save_labels(self.config.sign_dict)

        self.add_sign_btn.setEnabled(False)
        self.example_image = ExampleManager().load_example_image(self.current_label_name, self.config.example_image_path)

        self.sequence_counter = 0
        self.frame_counter = 0

        self.start_countdown("Starting in", 3)

    def ask_add_more_signs(self):
        reply = QMessageBox.question(self, "Add More Sign", "Would you like to add another sign?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.config_manager.save_labels(self.config.sign_dict)
            self.sign_input.setText("")
            self.show_instructions("Enter the sign you want to train and click 'Add Sign'")
            self.add_sign_btn.setEnabled(True)
            self.current_label_name = None
            self.example_image = None
            self.capturing = False
            self.sequence_counter = 0
            self.frame_counter = 0
        else:
            self.config_manager.save_labels(self.config.sign_dict)
            train_model(
                model_file_path=self.config.model_file_path,
                landmarks_file_path=self.config.landmarks_file_path,
                sign_dict=self.config.sign_dict
            )
            QMessageBox.information(self, "Training Completed", "Training completed.")
            self.sign_input.setText("")
            self.show_instructions("Enter the sign you want to train and click 'Add Sign'")
            self.add_sign_btn.setEnabled(True)
            self.current_label_name = None
            self.example_image = None

    def closeEvent(self, event):
        if self.cap and self.cap.isOpened():
            self.cap.release()
        super().closeEvent(event)

def main():
    app = QApplication(sys.argv)
    window = SignTrainerWindow('./config/eng/labels_eng.json')
    window.show()
    QTimer.singleShot(0, window.start_camera)
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
