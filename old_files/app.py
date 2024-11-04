import sys
from PySide6.QtWidgets import QApplication
from GUI.front_page import MySideBar

def main():
    app = QApplication(sys.argv)
    window = MySideBar()
    window.show()
    app.exec()

if __name__ == "__main__":
    main()
