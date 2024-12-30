from __future__ import annotations
import cv2
import numpy as np
from typing import Optional

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QMessageBox
)
from PySide6.QtCore import QTimer, Qt, QEvent
from PySide6.QtGui import QImage, QPixmap

from config.config_utils import ConfigManager, Config
from utils.logging_utils import setup_logger
from utils.vision_utils import VisionUtils
from utils.examples_utils import ExampleManager
from utils.camera_utils import CameraHandler

from module.sign_trainer.collect_signs.collect_signs import CollectSignsHandler
from module.sign_trainer.sign_register.sign_register import SignRegisterHandler

logger = setup_logger(__name__)

class SignTrainerWindow(QMainWindow):
    """
    Demonstrates a 3-stage layout with two distinct Back buttons:
      Stage 1: Input + Add Sign
      Stage 2: Choose Videos + Open Camera + Back to Stage 1
      Stage 3: Actual camera or video flow + Back to Stage 2
    """

    def __init__(self, config_file_path: str) -> None:
        super().__init__()
        self.config_manager = ConfigManager(config_file_path)
        self.config: Config = self.config_manager.load_config()

        # Layout direction from config
        if self.config.rtl:
            self.setLayoutDirection(Qt.RightToLeft)
        else:
            self.setLayoutDirection(Qt.LeftToRight)

        # Vision Model
        self.vision = VisionUtils()
        self.holistic = self.vision.get_holistic_model(
            min_detection_confidence=0.3,
            min_tracking_confidence=0.3
        )

        # Internal states
        self.draw_landmarks_enabled = True
        self.current_label_name: Optional[str] = None
        self.example_image: Optional[np.ndarray] = None
        self.capturing = False

        # Camera
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.camera: Optional[CameraHandler] = None

        # Handlers
        self.collect_handler = CollectSignsHandler(self)
        self.register_handler = SignRegisterHandler(self)

        # If you have a file-drop window, store reference here:
        self.file_drop_window = None

        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Instructions label
        self.instruction_label = QLabel("Enter the sign and click 'Add Sign'")
        self.instruction_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.instruction_label)

        #
        # We'll put everything in a single horizontal layout
        # and manage visibility for stage transitions.
        #
        button_layout = QHBoxLayout()
        main_layout.addLayout(button_layout)

        #
        # Stage 1
        #
        self.sign_input = QLineEdit()
        self.sign_input.setPlaceholderText("Enter letter/number/word")
        button_layout.addWidget(self.sign_input)

        self.add_sign_btn = QPushButton("Add Sign")
        # The sign_register code will hide Stage 1 and show Stage 2
        self.add_sign_btn.clicked.connect(self.register_handler.on_add_sign_clicked)
        button_layout.addWidget(self.add_sign_btn)

        #
        # Stage 2
        #
        self.choose_videos_btn = QPushButton("Choose Videos")
        self.choose_videos_btn.setVisible(False)  # Hidden until Add Sign is clicked
        self.choose_videos_btn.clicked.connect(self.on_choose_videos_clicked)
        button_layout.addWidget(self.choose_videos_btn)

        self.open_camera_btn = QPushButton("Open Camera")
        self.open_camera_btn.setVisible(False)  # Hidden until Add Sign is clicked
        self.open_camera_btn.clicked.connect(self.on_open_camera_clicked)
        button_layout.addWidget(self.open_camera_btn)

        # Back button for Stage 2 => Stage 1
        self.back_btn_stage1 = QPushButton("Back to Input")
        self.back_btn_stage1.setVisible(False)
        self.back_btn_stage1.clicked.connect(self.on_back_to_stage1_clicked)
        button_layout.addWidget(self.back_btn_stage1)

        #
        # Stage 3 (Camera or Videos)
        #
        # If the user picks "Open Camera", we might show extra camera controls
        # or a "Start Train" button. For now, let's do a minimal approach.
        #
        # We'll just have a back button to Stage 2:
        self.back_btn_stage2 = QPushButton("Back to Options")
        self.back_btn_stage2.setVisible(False)
        self.back_btn_stage2.clicked.connect(self.on_back_to_stage2_clicked)
        button_layout.addWidget(self.back_btn_stage2)

        # Example: a "Toggle Landmarks" button to use during camera
        self.toggle_landmarks_btn = QPushButton("Toggle Landmarks")
        self.toggle_landmarks_btn.setVisible(False)
        self.toggle_landmarks_btn.clicked.connect(self.toggle_draw_landmarks)
        button_layout.addWidget(self.toggle_landmarks_btn)

        #
        # Camera display
        #
        self.camera_label = QLabel()
        self.camera_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.camera_label)

        self.frame_count_label = QLabel("")
        self.frame_count_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.frame_count_label)

        self.setWindowTitle("Sign Trainer")
        self.resize(800, 600)

    #
    # Stage Navigation
    #
    def show_stage1(self):
        """
        Stage 1: Show input & Add Sign. Hide everything else.
        """
        # Stage 1
        self.sign_input.setVisible(True)
        self.add_sign_btn.setVisible(True)

        # Stage 2
        self.choose_videos_btn.setVisible(False)
        self.open_camera_btn.setVisible(False)
        self.back_btn_stage1.setVisible(False)

        # Stage 3
        self.back_btn_stage2.setVisible(False)
        self.toggle_landmarks_btn.setVisible(False)

        self.show_instructions("Enter the sign you want to train and click 'Add Sign'")

    def show_stage2(self):
        """
        Stage 2: Hide Stage 1, show "Choose Videos", "Open Camera", and "Back to Stage 1".
        """
        # Stage 1
        self.sign_input.setVisible(False)
        self.add_sign_btn.setVisible(False)

        # Stage 2
        self.choose_videos_btn.setVisible(True)
        self.open_camera_btn.setVisible(True)
        self.back_btn_stage1.setVisible(True)

        # Stage 3
        self.back_btn_stage2.setVisible(False)
        self.toggle_landmarks_btn.setVisible(False)

        self.show_instructions("Choose Videos or Open Camera, or go Back to Input.")

    def show_stage3_camera(self):
        """
        Stage 3: Hide stage 2 buttons, show camera controls + "Back to Stage 2"
        """
        # Stage 2
        self.choose_videos_btn.setVisible(False)
        self.open_camera_btn.setVisible(False)
        self.back_btn_stage1.setVisible(False)

        # Stage 3
        self.back_btn_stage2.setVisible(True)
        self.toggle_landmarks_btn.setVisible(True)

    def show_stage3_videos(self):
        """
        Stage 3: Hide stage 2 buttons, show "Back to Stage 2" for the videos approach.
        """
        # Stage 2
        self.choose_videos_btn.setVisible(False)
        self.open_camera_btn.setVisible(False)
        self.back_btn_stage1.setVisible(False)

        # Stage 3
        self.back_btn_stage2.setVisible(True)
        # Possibly hide toggle_landmarks if it's camera-specific
        self.toggle_landmarks_btn.setVisible(False)

    #
    # Button Callbacks
    #
    def on_back_to_stage1_clicked(self):
        # Stage 1: Show input + "Add Sign"
        self.sign_input.setVisible(True)
        self.add_sign_btn.setVisible(True)

        # IMPORTANT: Re-enable the Add Sign button
        self.add_sign_btn.setEnabled(True)

        # Stage 2: Hide "Choose Videos", "Open Camera", and "Back"
        self.choose_videos_btn.setVisible(False)
        self.open_camera_btn.setVisible(False)
        self.back_btn_stage1.setVisible(False)

        # If you want to clear the input:
        self.sign_input.clear()

        # Optionally reset instructions (or other UI text)
        self.show_instructions("Enter the sign you want to train and click 'Add Sign'")

    def on_back_to_stage2_clicked(self):
        """
        User at Stage 3 => goes back to Stage 2 (choose videos, open camera).
        """
        # If camera is running, let's stop it
        if self.camera:
            self.timer.stop()
            self.camera.release()
            self.camera = None
            self.camera_label.clear()

        # If file_drop_window is open, close it
        if self.file_drop_window is not None:
            self.file_drop_window.close()
            self.file_drop_window = None

        self.show_stage2()

    def on_choose_videos_clicked(self):
        """
        User wants to pick videos. Show stage 3 (video approach).
        """
        self.show_stage3_videos()
        self.show_instructions("Selecting videos... Press 'Back to Options' to go back.")

        # If using a file-drop window:
        from GUI.sign_trainer.file_drop.file_drop import LandmarkExtractorGUI
        if self.file_drop_window:
            self.file_drop_window.close()
        self.file_drop_window = LandmarkExtractorGUI()
        self.file_drop_window.show()

    def on_open_camera_clicked(self):
        """
        User wants to open the camera. Show stage 3 (camera approach).
        """
        self.show_stage3_camera()
        self.show_instructions("Camera active. Press 'Back to Options' to return.")

        # Start camera
        self.start_camera()

        # (Optional) load example image for the sign
        self.example_image = ExampleManager().load_example_image(
            self.current_label_name,
            self.config.example_image_path
        )

    #
    # Camera-Related
    #
    def start_camera(self):
        try:
            self.camera = CameraHandler(device_index=0)
        except RuntimeError as e:
            logger.error(str(e))
            QMessageBox.critical(self, "Camera Error", str(e))
            return
        self.timer.start(30)

    def update_frame(self):
        if not self.camera:
            return
        try:
            frame = self.camera.get_frame()
        except RuntimeError as e:
            logger.error(str(e))
            self.show_instructions("Unable to read frame from camera.")
            return

        # Mediapipe detection
        results = self.vision.mediapipe_detection(frame, self.holistic)
        if self.draw_landmarks_enabled and results is not None:
            self.vision.draw_styled_landmarks(frame, results)

        # Overlay example sign if available
        if self.example_image is not None:
            ExampleManager().overlay_example_sign(frame, self.example_image)

        # If capturing data, collect
        if self.capturing:
            self.collect_handler.collect_keypoints(results)

        # Convert to QImage
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        self.camera_label.setPixmap(QPixmap.fromImage(qt_image))

    def toggle_draw_landmarks(self):
        self.draw_landmarks_enabled = not self.draw_landmarks_enabled
        state = "ON" if self.draw_landmarks_enabled else "OFF"
        self.show_instructions(f"Styled landmarks: {state}")

    #
    # Utility
    #
    def show_instructions(self, text: str):
        self.instruction_label.setText(text)

    def closeEvent(self, event: QEvent):
        if self.camera:
            self.camera.release()
        super().closeEvent(event)
