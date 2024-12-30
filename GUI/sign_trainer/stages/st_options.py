# GUI/sign_trainer/stages/st_options.py

from __future__ import annotations
from typing import TYPE_CHECKING

from PySide6.QtWidgets import QWidget, QLabel, QPushButton, QVBoxLayout
from PySide6.QtCore import Qt

if TYPE_CHECKING:
    from ..st_main_window import SignTrainerMainWindow

class Stage2OptionsWidget(QWidget):
    """
    A widget for Stage 2: 'Choose Videos' or 'Open Camera'
    plus a 'Back to Stage 1' button.
    """
    def __init__(self, parent_window: SignTrainerMainWindow):
        super().__init__()
        self.parent_window = parent_window

        layout = QVBoxLayout(self)

        self.instruction_label = QLabel("Stage 2: Choose Videos or Open Camera")
        self.instruction_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.instruction_label)

        # "Choose Videos"
        self.choose_videos_btn = QPushButton("Choose Videos")
        self.choose_videos_btn.clicked.connect(self.on_choose_videos)
        layout.addWidget(self.choose_videos_btn)

        # "Open Camera"
        self.open_camera_btn = QPushButton("Open Camera")
        self.open_camera_btn.clicked.connect(self.on_open_camera)
        layout.addWidget(self.open_camera_btn)

        # Back to Stage 1
        self.back_btn = QPushButton("Back to Stage 1")
        self.back_btn.clicked.connect(self.on_back_to_stage1)
        layout.addWidget(self.back_btn)

    def on_choose_videos(self):
        """
        For example, open file_drop or navigate to Stage 3.
        """
        self.instruction_label.setText("Choose Videos clicked (not yet implemented).")
        # Possibly self.parent_window.go_to_stage3()
        # Or open your file-drop window from file_drop.py

    def on_open_camera(self):
        """
        Move to Stage 3, which shows camera logic.
        """
        self.parent_window.go_to_stage3()

    def on_back_to_stage1(self):
        """
        Return to stage 1.
        """
        self.parent_window.go_to_stage1()
