
import sys
from PySide6.QtWidgets import QApplication
from GUI.interpeter.interpeter_gui import SignLanguageApp

# import module


# def main():
#     module.add_sign('./config/eng/labels_eng.json')
    # module.add_sign()
    # module.add_sign('./config/heb/labels_heb.json')

def main():
    """
    Entry point for the application.
    """
    # Initialize the QApplication
    app = QApplication(sys.argv)

    # Create and show the main window
    config_file_path = "./config/eng/labels_eng.json"
    window = SignLanguageApp(config_file_path)
    window.show()

    # Execute the application event loop
    sys.exit(app.exec())




if __name__ == "__main__":
    main()
