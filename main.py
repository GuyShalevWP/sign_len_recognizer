from __future__ import annotations # Allows forward references in type hints
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer
from GUI.sign_trainer.sign_trainer_gui import SignTrainerWindow

def main() -> None:
    app = QApplication(sys.argv)
    window = SignTrainerWindow('./config/eng/labels_eng.json')
    window.show()
    QTimer.singleShot(0, window.start_camera)
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
