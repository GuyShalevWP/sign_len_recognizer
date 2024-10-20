from PyQt6.QtWidgets import QWidget, QPushButton, QVBoxLayout, QLabel, QLineEdit
from PyQt6.QtCore import Qt, QTimer
from GUI.letter_trainer_gui import LetterTrainerGUI
from GUI.recognizer_gui import RecognizerGUI

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Sign Language Recognition App")

        # GestureRecognizer and LetterTrainerGUI instances
        self.recognizer_gui = RecognizerGUI(self)  # Initialize recognizer GUI first
        self.letter_trainer_gui = LetterTrainerGUI(self)  # Initialize letter trainer GUI first

        # Create buttons
        self.train_button = QPushButton("Train Letter")
        self.recognize_button = QPushButton("Recognize Sign")
        self.go_back_button = QPushButton("Go Back")
        self.go_back_button.hide()

        # Input for letter training
        self.letter_input = QLineEdit(self)
        self.letter_input.setPlaceholderText("Enter letter (A-Z) to train")
        self.letter_input.hide()

        # Start training button
        self.start_training_button = QPushButton("Start Training")
        self.start_training_button.hide()
        # Now that letter_trainer_gui is initialized, connect the start_training_button to its method
        self.start_training_button.clicked.connect(self.letter_trainer_gui.start_letter_training)

        # Create a QLabel to display the video feed
        self.video_label = QLabel(self)
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Layout for buttons and components
        self.layout = QVBoxLayout()
        self.layout.addWidget(self.train_button)
        self.layout.addWidget(self.recognize_button)
        self.layout.addWidget(self.letter_input)
        self.layout.addWidget(self.start_training_button)
        self.layout.addWidget(self.video_label)
        self.layout.addWidget(self.go_back_button)
        self.setLayout(self.layout)

        # Timer for video feed updates
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_frame)  # Call the update_frame method when the timer times out

        # Connect buttons to functions
        self.train_button.clicked.connect(self.letter_trainer_gui.show_letter_input)
        self.recognize_button.clicked.connect(self.recognizer_gui.start_recognition)
        self.go_back_button.clicked.connect(self.go_back)

    def update_frame(self):
        """ Delegate the update_frame call to RecognizerGUI """
        if self.recognizer_gui:
            self.recognizer_gui.update_frame()  # Delegate to recognizer GUI

    def go_back(self):
        """ Go back to the main screen """
        self.recognizer_gui.stop_recognition()
        self.letter_input.hide()
        self.start_training_button.hide()
        self.train_button.show()
        self.recognize_button.show()
        self.go_back_button.hide()
