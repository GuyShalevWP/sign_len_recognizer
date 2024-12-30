# GUI/sign_trainer/stage3_camera.py

from __future__ import annotations
from typing import TYPE_CHECKING, Optional

import cv2
import numpy as np

from PySide6.QtWidgets import QWidget, QLabel, QPushButton, QVBoxLayout
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QImage, QPixmap

if TYPE_CHECKING:
    from ..st_main_window import SignTrainerMainWindow

# If you have custom CameraHandler, VisionUtils, etc., import them here
# from utils.camera_utils import CameraHandler
# from utils.vision_utils import VisionUtils
# from utils.examples_utils import ExampleManager

class Stage3CameraWidget(QWidget):
    """
    A widget for Stage 3: showing the camera feed and a 'Back to Stage 2' button.
    """
    def __init__(self, parent_window: SignTrainerMainWindow):
        super().__init__()
        self.parent_window = parent_window

        layout = QVBoxLayout(self)

        self.instruction_label = QLabel("Stage 3: Camera feed here")
        self.instruction_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.instruction_label)

        # A label to display the camera frames
        self.camera_label = QLabel()
        self.camera_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.camera_label)

        # A back button to return to stage 2
        self.back_btn = QPushButton("Back to Stage 2")
        self.back_btn.clicked.connect(self.on_back_to_stage2)
        layout.addWidget(self.back_btn)

        # Optionally, a toggle landmarks or start train button
        # etc...
        self.toggle_landmarks_btn = QPushButton("Toggle Landmarks")
        layout.addWidget(self.toggle_landmarks_btn)

        #
        # If you want to handle camera logic here, you could:
        #
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.camera = None  # type: Optional[CameraHandler]

        # Start camera automatically? 
        # or call self.start_camera() from outside

    def start_camera(self):
        """
        Initialize and start the camera.
        """
        # Example only, adapt to your real camera logic
        # self.camera = CameraHandler(device_index=0)
        # self.timer.start(30)
        pass

    def stop_camera(self):
        """
        Release the camera and stop the timer.
        """
        if self.camera:
            # self.camera.release()
            self.camera = None
        self.timer.stop()

    def update_frame(self):
        """
        Called periodically by QTimer to capture and display frames.
        """
        if not self.camera:
            return
        # frame = self.camera.get_frame()
        # ... Do mediapipe detection, draw landmarks, convert to QImage ...
        # self.camera_label.setPixmap(QPixmap.fromImage(qt_image))
        pass

    def on_back_to_stage2(self):
        """
        User wants to go back to stage 2. 
        Stop camera, go to stage 2.
        """
        self.stop_camera()
        self.parent_window.go_to_stage2()
