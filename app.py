
import sys
from PySide6.QtWidgets import QApplication
from GUI.interpeter.interpeter_gui import SignLanguageApp
from GUI.speech_to_text.stt_gui import MainWindow
from module.sign_trainer.train_model.model_trainer import train_model

# from module.sign_trainer import add_sign


def main():
    # add_sign('./config/eng/labels_eng.json')
    # module.add_sign()
    # module.add_sign('./config/heb/labels_heb.json')
    from config.config_utils import ConfigManager, Config
    config: Config = ConfigManager("./config/eng/labels_eng.json").load_config()
    train_model(
        checkpoint_path="./model/eng/checkpoint/sign_language_eng.keras",
        model_file_path="./model/eng/final/sign_language_eng.keras",
        landmarks_file_path="./data/landmarks/eng",
        sign_dict=config.sign_dict
    )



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
    # transcription_window = MainWindow()
    # transcription_window.resize(600, 400)

    # Show both windows
    sign_language_window.show()
    # transcription_window.show()

    # Execute the application event loop
    sys.exit(app.exec())  



if __name__ == "__main__":
    main2()
