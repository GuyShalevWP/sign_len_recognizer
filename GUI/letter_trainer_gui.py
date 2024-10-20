from PyQt6.QtWidgets import QLineEdit
from modules.letter_trainer import LetterTrainer

class LetterTrainerGUI:
    def __init__(self, main_window):
        self.main_window = main_window

    def show_letter_input(self):
        """ Show input field for entering the letter to train """
        self.main_window.train_button.hide()
        self.main_window.recognize_button.hide()
        self.main_window.letter_input.show()
        self.main_window.start_training_button.show()
        self.main_window.go_back_button.show()

    def start_letter_training(self):
        """ Start letter training process """
        letter = self.main_window.letter_input.text().upper()
        if not letter.isalpha() or len(letter) != 1:
            self.main_window.letter_input.setPlaceholderText("Invalid input, enter a single letter!")
            return

        self.main_window.letter_input.hide()
        self.main_window.start_training_button.hide()

        # Initialize LetterTrainer and start training
        trainer = LetterTrainer()
        trainer.add_letter(letter)
