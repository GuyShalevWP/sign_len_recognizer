
import sys
from PySide6.QtWidgets import QApplication
from GUI.interpeter.interpeter_gui import SignLanguageApp
from GUI.speech_to_text.stt_gui import MainWindow
from GUI.sign_trainer.sign_trainer_gui import SignTrainerGUI

# import module


# def main():
#     module.add_sign('./config/eng/labels_eng.json')
    # module.add_sign()
    # module.add_sign('./config/heb/labels_heb.json')

def main1():
    # Path to your configuration file
    config_file_path = "path/to/your/config.json"

    # Initialize the application
    app = QApplication(sys.argv)



    # Pass SignTrainer to the GUI
    gui = SignTrainerGUI()
    gui.show()

    # Start the event loop
    sys.exit(app.exec())

def main2():
    """
    Entry point for the application.
    """
    # Initialize the QApplication
    app = QApplication(sys.argv)

    # Create the first window (SignLanguageApp)
    config_file_path = "./config/eng/labels_eng.json"
    sign_language_window = SignLanguageApp(config_file_path)

    # Create the second window (MainWindow)
    transcription_window = MainWindow()
    transcription_window.resize(600, 400)

    # Show both windows
    sign_language_window.show()
    transcription_window.show()

    # Execute the application event loop
    sys.exit(app.exec())  



if __name__ == "__main__":
    main1()
