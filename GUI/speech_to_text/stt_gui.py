from PySide6.QtWidgets import QMainWindow, QVBoxLayout, QTextEdit, QPushButton, QWidget
from module.speech_to_text.stt import SpeechToText


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Speech-to-Text")

        # Main layout
        self.text_display = QTextEdit(self)
        self.text_display.setReadOnly(True)
        self.start_button = QPushButton("Start", self)
        self.stop_button = QPushButton("Stop", self)
        self.stop_button.setEnabled(False)

        layout = QVBoxLayout()
        layout.addWidget(self.text_display)
        layout.addWidget(self.start_button)
        layout.addWidget(self.stop_button)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # SpeechToText instance
        self.speech_to_text = SpeechToText()

        # Connect buttons
        self.start_button.clicked.connect(self.start_transcription)
        self.stop_button.clicked.connect(self.stop_transcription)

        # Start transcription automatically on launch
        self.start_transcription()

    def append_transcription(self, text):
        """
        Append transcriptions to the text display.
        """
        self.text_display.append(text)

    def start_transcription(self):
        """
        Start the speech-to-text process.
        """
        try:
            self.speech_to_text.start(self.append_transcription)
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
        except RuntimeError as e:
            self.text_display.append(str(e))

    def stop_transcription(self):
        """
        Stop the speech-to-text process.
        """
        self.speech_to_text.stop()
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
