# GUI/sign_trainer/stage1_input.py

from __future__ import annotations
from typing import TYPE_CHECKING

from PySide6.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QIntValidator

if TYPE_CHECKING:
    from ..st_main_window import SignTrainerMainWindow

class Stage1InputWidget(QWidget):
    """
    A simple widget for Stage 1: the sign input and 'Add Sign' button.
    """
    def __init__(self, parent_window: SignTrainerMainWindow):
        super().__init__()
        self.parent_window = parent_window  # The QMainWindow that hosts us

        layout = QVBoxLayout(self)
        
        self.instruction_label = QLabel("Stage 1: Enter your sign and click 'Add Sign'")
        self.instruction_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.instruction_label)

        # Example input
        self.sign_input = QLineEdit()
        self.sign_input.setPlaceholderText("Enter letter/number/word")
        layout.addWidget(self.sign_input)

        self.add_sign_btn = QPushButton("Add Sign")
        self.add_sign_btn.clicked.connect(self.on_add_sign_clicked)
        layout.addWidget(self.add_sign_btn)

    def on_add_sign_clicked(self):
        """
        Called when user clicks 'Add Sign'. 
        We'll do minimal logic here, then move to stage 2.
        In reality, you'd call your sign_register logic or 
        store something in the parent's config, etc.
        """
        user_input = self.sign_input.text().strip().upper()
        if not user_input:
            self.instruction_label.setText("Please enter a valid sign!")
            return

        # Store or process the sign...
        self.instruction_label.setText(f"Sign '{user_input}' accepted!")

        # (Optionally call parent's methods or handlers)
        # e.g., self.parent_window.config_manager.save_labels(...)

        # Now navigate to Stage 2
        self.parent_window.go_to_stage2()
