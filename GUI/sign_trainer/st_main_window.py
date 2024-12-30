# GUI/sign_trainer/st_main_window.py

from __future__ import annotations
import sys
from typing import Optional

from PySide6.QtWidgets import QMainWindow, QWidget, QStackedWidget, QVBoxLayout
from PySide6.QtCore import Qt

from config.config_utils import ConfigManager, Config
from utils.logging_utils import setup_logger

# Import our stage widgets
from .stages.st_input import Stage1InputWidget
from .stages.st_options import Stage2OptionsWidget
from .stages.st_camera import Stage3CameraWidget

logger = setup_logger(__name__)

class SignTrainerMainWindow(QMainWindow):
    """
    A QMainWindow that hosts a QStackedWidget with multiple "stage" widgets:
      - Stage 1: Input
      - Stage 2: Options ("Choose Videos", "Open Camera")
      - Stage 3: Camera or other flow
    """
    def __init__(self, config_file_path: str):
        super().__init__()

        self.config_manager = ConfigManager(config_file_path)
        self.config: Config = self.config_manager.load_config()

        # If you need left-to-right vs. right-to-left
        if self.config.rtl:
            self.setLayoutDirection(Qt.RightToLeft)
        else:
            self.setLayoutDirection(Qt.LeftToRight)

        # Central widget & layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # The QStackedWidget will host our three stages
        self.stacked_widget = QStackedWidget()
        layout.addWidget(self.stacked_widget)

        # Create each stage widget, passing 'self' so they can navigate
        self.stage1_input = Stage1InputWidget(self)
        self.stage2_options = Stage2OptionsWidget(self)
        self.stage3_camera = Stage3CameraWidget(self)

        # Add them to the stack
        self.stacked_widget.addWidget(self.stage1_input)   # index 0
        self.stacked_widget.addWidget(self.stage2_options) # index 1
        self.stacked_widget.addWidget(self.stage3_camera)  # index 2

        # Show stage 1 by default
        self.stacked_widget.setCurrentIndex(0)

        self.setWindowTitle("Sign Trainer (Split Version)")
        self.resize(800, 600)

    #
    # Public methods to navigate between stages
    #
    def go_to_stage1(self):
        """Show the stage 1 widget."""
        self.stacked_widget.setCurrentIndex(0)

    def go_to_stage2(self):
        """Show the stage 2 widget."""
        self.stacked_widget.setCurrentIndex(1)

    def go_to_stage3(self):
        """Show the stage 3 widget."""
        self.stacked_widget.setCurrentIndex(2)
