import sys
from PyQt6.QtWidgets import QApplication
from GUI.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.resize(800, 600)  # Adjust window size to fit the video feed
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
