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
    The main window class for the sign trainer GUI application. It initializes
    the user interface, manages the camera, handles sign addition and collection,
    and integrates with separate handlers for collecting signs and registering signs.
    """

    def __init__(self, config_file_path: str) -> None:
        """
        Initialize the SignTrainerWindow.

        Parameters
        ----------
        config_file_path : str
            The path to the configuration file containing model and label paths.

        Notes
        -----
        This method sets up the configuration, initializes vision models, 
        creates handlers, and prepares the GUI components. It does not 
        start the camera; the camera is started via `start_camera()`.
        """
        super().__init__()
        self.config_manager: ConfigManager = ConfigManager(config_file_path)
        self.config: Config = self.config_manager.load_config()

        # Set layout direction based on configuration
        if self.config.rtl:
            self.setLayoutDirection(Qt.RightToLeft)
        else:
            self.setLayoutDirection(Qt.LeftToRight)

        # Initialize the vision model
        self.vision: VisionUtils = VisionUtils()
        self.holistic = self.vision.get_holistic_model(
            min_detection_confidence=0.3,
            min_tracking_confidence=0.3
        )

        # Initial states and configurations
        self.draw_landmarks_enabled: bool = True
        self.current_label_name: Optional[str] = None
        self.example_image: Optional[np.ndarray] = None
        self.capturing: bool = False
        self.countdown_active: bool = False
        self.countdown_value: int = 0

        # Paths and collection parameters
        self.landmarks_dir: str = self.config.landmarks_file_path
        self.num_sequences: int = 30
        self.sequence_length: int = 30
        self.sequence_counter: int = 0
        self.frame_counter: int = 0

        # Camera and timer
        self.timer: QTimer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.camera: Optional[CameraHandler] = None

        # Handlers for collecting signs and registering signs
        self.collect_handler: CollectSignsHandler = CollectSignsHandler(self)
        self.register_handler: SignRegisterHandler = SignRegisterHandler(self)

        self.init_ui()

    def init_ui(self) -> None:
        """
        Set up the user interface elements of the main window.

        Notes
        -----
        This method creates and arranges the GUI components including:
        - Input fields for sign labels.
        - Buttons to add signs and toggle landmarks.
        - A label to display camera frames.
        - A label to show instructions and frame counts.

        No parameters or returns.
        """
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()

        # Instructions label at the top
        self.instruction_label: QLabel = QLabel("Enter the sign and click 'Add Sign'")
        self.instruction_label.setAlignment(Qt.AlignCenter)

        # Input layout for sign input and buttons
        input_layout = QHBoxLayout()
        self.sign_input: QLineEdit = QLineEdit()
        self.sign_input.setPlaceholderText("Enter letter/number/word")
        self.add_sign_btn: QPushButton = QPushButton("Add Sign")
        self.add_sign_btn.clicked.connect(self.register_handler.on_add_sign_clicked)

        self.toggle_landmarks_btn: QPushButton = QPushButton("Toggle Landmarks")
        self.toggle_landmarks_btn.clicked.connect(self.toggle_draw_landmarks)

        input_layout.addWidget(self.sign_input)
        input_layout.addWidget(self.add_sign_btn)
        input_layout.addWidget(self.toggle_landmarks_btn)

        # Camera display label
        self.camera_label: QLabel = QLabel()
        self.camera_label.setAlignment(Qt.AlignCenter)

        # Frame count label for sequences and frames
        self.frame_count_label: QLabel = QLabel("")
        self.frame_count_label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.instruction_label)
        layout.addLayout(input_layout)
        layout.addWidget(self.camera_label)
        layout.addWidget(self.frame_count_label)

        central_widget.setLayout(layout)
        self.setWindowTitle("Sign Trainer")
        self.resize(800, 600)

    def toggle_draw_landmarks(self) -> None:
        """
        Toggle the drawing of landmarks on the video frames.

        Notes
        -----
        When enabled, detected landmarks are drawn over the camera feed.
        Toggling this feature updates the instructions label to show
        whether it is ON or OFF.
        """
        self.draw_landmarks_enabled = not self.draw_landmarks_enabled
        state = "ON" if self.draw_landmarks_enabled else "OFF"
        self.show_instructions(f"Styled landmarks: {state}")

    def show_instructions(self, text: str) -> None:
        """
        Update the instructions label with the provided text.

        Parameters
        ----------
        text : str
            The text to display in the instructions label.
        """
        self.instruction_label.setText(text)

    def start_camera(self) -> None:
        """
        Start the camera by initializing a CameraHandler and starting the timer for frame updates.

        Raises
        ------
        RuntimeError
            If the camera cannot be opened. In this case, the method shows a critical
            message box and logs an error, then returns without starting the camera feed.
        """
        try:
            self.camera = CameraHandler(device_index=0)
        except RuntimeError as e:
            logger.error(str(e))
            QMessageBox.critical(self, "Camera Error", str(e))
            return

        self.timer.start(30)

    def update_frame(self) -> None:
        """
        Update the camera frame display.

        Notes
        -----
        - Grabs a frame from the camera using CameraHandler.
        - Processes the frame with mediapipe detection and draws landmarks if enabled.
        - Overlays an example image if available.
        - If currently capturing frames (for sign collection), it calls `collect_keypoints()` from the collect handler.
        - Converts the frame to QImage and updates the camera_label pixmap.

        In case of errors (e.g., unable to get a frame), logs the error and shows instructions.
        """
        if self.camera is None:
            return

        try:
            frame = self.camera.get_frame()
        except RuntimeError as e:
            logger.error(str(e))
            self.show_instructions("Unable to read frame from camera.")
            return

        results = self.vision.mediapipe_detection(frame, self.holistic)

        if self.draw_landmarks_enabled and results is not None:
            self.vision.draw_styled_landmarks(frame, results)

        if self.example_image is not None:
            ExampleManager().overlay_example_sign(frame, self.example_image)

        if self.capturing:
            self.collect_handler.collect_keypoints(results)

        # Convert frame to QImage and display
        display_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = display_image.shape
        bytes_per_line = ch * w
        qt_image = QImage(display_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        self.camera_label.setPixmap(QPixmap.fromImage(qt_image))

    def closeEvent(self, event: QEvent) -> None:
        """
        Handle window close event.

        Notes
        -----
        If the camera is opened, release it before closing. This ensures that camera resources
        are properly freed.
        
        Parameters
        ----------
        event : QEvent
            The close event triggered when the user attempts to close the window.
        """
        if self.camera is not None:
            self.camera.release()
        super().closeEvent(event)
