from PySide6.QtWidgets import QMainWindow, QMenu
from PySide6.QtGui import QAction
from GUI.ui_index import Ui_MainWindow
from GUI.recognize.recognize_page import RecognizePage

class MySideBar(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("SideBar Menu")

    #Hide Widget Menu
        self.icon_only_widget.setHidden(True)
    
    # Initialize RecognizePage and add it to the "Recognize" stacked page
        self.recognize_page = RecognizePage(self.page_2)
        self.recognize_page.setGeometry(0, 0, 900, 750)  # Adjust geometry as needed

    #Connect buttons to switch to diffent pages
        self.dashboard_btn_1.clicked.connect(self.switch_to_dashboard_page)
        self.dashboard_btn_2.clicked.connect(self.switch_to_dashboard_page)

        self.recognize_btn_1.clicked.connect(self.switch_to_recognize_page)
        self.recognize_btn_2.clicked.connect(self.switch_to_recognize_page)

        self.teach_btn_1.clicked.connect(self.switch_to_teach_page)
        self.teach_btn_2.clicked.connect(self.switch_to_teach_page)

        self.stt_btn_1.clicked.connect(self.switch_to_stt_page)
        self.stt_btn_2.clicked.connect(self.switch_to_stt_page)

        self.settings_btn_1.clicked.connect(self.switch_to_settings_page)
        self.settings_btn_2.clicked.connect(self.switch_to_settings_page)

    #Methids to switch to diffrent pages
    def switch_to_dashboard_page(self):
        self.stackedWidget.setCurrentIndex(0)
        self.recognize_page.stop_recognition()

    def switch_to_recognize_page(self):
        self.stackedWidget.setCurrentIndex(1)
        self.recognize_page.start_recognition()

    def switch_to_teach_page(self):
        self.stackedWidget.setCurrentIndex(2)
        self.recognize_page.stop_recognition()

    def switch_to_stt_page(self):
        self.stackedWidget.setCurrentIndex(3)
        self.recognize_page.stop_recognition()

    def switch_to_settings_page(self):
        self.stackedWidget.setCurrentIndex(4)
        self.recognize_page.stop_recognition()
