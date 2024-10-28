# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'index.ui'
##
## Created by: Qt User Interface Compiler version 6.8.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QGridLayout, QHBoxLayout, QLabel,
    QLineEdit, QMainWindow, QPushButton, QSizePolicy,
    QSpacerItem, QStackedWidget, QVBoxLayout, QWidget)
import GUI.resources_rc

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1228, 865)
        MainWindow.setMaximumSize(QSize(1228, 865))
        MainWindow.setStyleSheet(u"")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.centralwidget.setMaximumSize(QSize(1231, 867))
        self.centralwidget.setStyleSheet(u"background-color: rgb(7, 15, 43);\n"
"color: rgb(146, 144, 195);")
        self.widget = QWidget(self.centralwidget)
        self.widget.setObjectName(u"widget")
        self.widget.setGeometry(QRect(1, 1, 1221, 868))
        self.gridLayout = QGridLayout(self.widget)
        self.gridLayout.setObjectName(u"gridLayout")
        self.gridLayout.setContentsMargins(0, 0, 0, 0)
        self.icon_only_widget = QWidget(self.widget)
        self.icon_only_widget.setObjectName(u"icon_only_widget")
        self.icon_only_widget.setMinimumSize(QSize(70, 0))
        self.icon_only_widget.setMaximumSize(QSize(71, 16777215))
        self.icon_only_widget.setStyleSheet(u"QWidget{\n"
"	background-color: rgb(27, 26, 85);\n"
"	height: 30px;\n"
"	border-top-right-radius: 15px;\n"
"	border-bottom-right-radius: 15px;\n"
"}\n"
"\n"
"QPushButton{\n"
"	padding: 5px 0;\n"
"	border: none;\n"
"}\n"
"\n"
"")
        self.verticalLayout_6 = QVBoxLayout(self.icon_only_widget)
        self.verticalLayout_6.setObjectName(u"verticalLayout_6")
        self.verticalLayout_6.setContentsMargins(0, 30, 0, 0)
        self.mainTitle_1 = QHBoxLayout()
        self.mainTitle_1.setObjectName(u"mainTitle_1")
        self.menu_icon_btn = QPushButton(self.icon_only_widget)
        self.menu_icon_btn.setObjectName(u"menu_icon_btn")
        icon = QIcon()
        icon.addFile(u":/icons/packman.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.menu_icon_btn.setIcon(icon)
        self.menu_icon_btn.setIconSize(QSize(34, 34))
        self.menu_icon_btn.setCheckable(True)
        self.menu_icon_btn.setChecked(False)
        self.menu_icon_btn.setAutoDefault(False)

        self.mainTitle_1.addWidget(self.menu_icon_btn)


        self.verticalLayout_6.addLayout(self.mainTitle_1)

        self.verticalLayout_3 = QVBoxLayout()
        self.verticalLayout_3.setSpacing(10)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(-1, 35, -1, -1)
        self.dashboard_btn_1 = QPushButton(self.icon_only_widget)
        self.dashboard_btn_1.setObjectName(u"dashboard_btn_1")
        font = QFont()
        font.setPointSize(14)
        self.dashboard_btn_1.setFont(font)
        self.dashboard_btn_1.setStyleSheet(u"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}\n"
"")
        icon1 = QIcon()
        icon1.addFile(u":/icons/dashboard-bold.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.dashboard_btn_1.setIcon(icon1)
        self.dashboard_btn_1.setIconSize(QSize(24, 24))
        self.dashboard_btn_1.setCheckable(True)
        self.dashboard_btn_1.setAutoExclusive(True)

        self.verticalLayout_3.addWidget(self.dashboard_btn_1)

        self.recognize_btn_1 = QPushButton(self.icon_only_widget)
        self.recognize_btn_1.setObjectName(u"recognize_btn_1")
        self.recognize_btn_1.setFont(font)
        self.recognize_btn_1.setStyleSheet(u"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}\n"
"")
        icon2 = QIcon()
        icon2.addFile(u":/icons/photo-camera-interface-symbol-for.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.recognize_btn_1.setIcon(icon2)
        self.recognize_btn_1.setIconSize(QSize(24, 24))
        self.recognize_btn_1.setCheckable(True)
        self.recognize_btn_1.setAutoExclusive(True)

        self.verticalLayout_3.addWidget(self.recognize_btn_1)

        self.teach_btn_1 = QPushButton(self.icon_only_widget)
        self.teach_btn_1.setObjectName(u"teach_btn_1")
        self.teach_btn_1.setFont(font)
        self.teach_btn_1.setStyleSheet(u"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}\n"
"")
        icon3 = QIcon()
        icon3.addFile(u":/icons/graduation-hat.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.teach_btn_1.setIcon(icon3)
        self.teach_btn_1.setIconSize(QSize(24, 24))
        self.teach_btn_1.setCheckable(True)
        self.teach_btn_1.setAutoExclusive(True)

        self.verticalLayout_3.addWidget(self.teach_btn_1)

        self.stt_btn_1 = QPushButton(self.icon_only_widget)
        self.stt_btn_1.setObjectName(u"stt_btn_1")
        self.stt_btn_1.setFont(font)
        self.stt_btn_1.setStyleSheet(u"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}\n"
"")
        icon4 = QIcon()
        icon4.addFile(u":/icons/text-to-speech-bold.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.stt_btn_1.setIcon(icon4)
        self.stt_btn_1.setIconSize(QSize(24, 24))
        self.stt_btn_1.setCheckable(True)
        self.stt_btn_1.setAutoExclusive(True)

        self.verticalLayout_3.addWidget(self.stt_btn_1)


        self.verticalLayout_6.addLayout(self.verticalLayout_3)

        self.verticalSpacer_2 = QSpacerItem(20, 434, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_6.addItem(self.verticalSpacer_2)

        self.verticalLayout_4 = QVBoxLayout()
        self.verticalLayout_4.setSpacing(20)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.verticalLayout_4.setContentsMargins(-1, -1, -1, 15)
        self.settings_btn_1 = QPushButton(self.icon_only_widget)
        self.settings_btn_1.setObjectName(u"settings_btn_1")
        self.settings_btn_1.setFont(font)
        self.settings_btn_1.setStyleSheet(u"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}\n"
"")
        icon5 = QIcon()
        icon5.addFile(u":/icons/settings.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.settings_btn_1.setIcon(icon5)
        self.settings_btn_1.setIconSize(QSize(24, 24))
        self.settings_btn_1.setCheckable(True)
        self.settings_btn_1.setAutoExclusive(True)

        self.verticalLayout_4.addWidget(self.settings_btn_1)

        self.exit_btn_1 = QPushButton(self.icon_only_widget)
        self.exit_btn_1.setObjectName(u"exit_btn_1")
        self.exit_btn_1.setFont(font)
        self.exit_btn_1.setStyleSheet(u"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}\n"
"")
        icon6 = QIcon()
        icon6.addFile(u":/icons/logout.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.exit_btn_1.setIcon(icon6)
        self.exit_btn_1.setIconSize(QSize(24, 24))
        self.exit_btn_1.setCheckable(True)
        self.exit_btn_1.setAutoExclusive(True)

        self.verticalLayout_4.addWidget(self.exit_btn_1)


        self.verticalLayout_6.addLayout(self.verticalLayout_4)


        self.gridLayout.addWidget(self.icon_only_widget, 0, 0, 1, 1)

        self.icon_text_widget = QWidget(self.widget)
        self.icon_text_widget.setObjectName(u"icon_text_widget")
        self.icon_text_widget.setMinimumSize(QSize(231, 0))
        self.icon_text_widget.setMaximumSize(QSize(231, 16777215))
        self.icon_text_widget.setStyleSheet(u"QWidget{\n"
"	background-color: rgb(27, 26, 85);\n"
"	border-top-right-radius: 15px;\n"
"	border-bottom-right-radius: 15px;\n"
"}\n"
"\n"
"QPushButton{\n"
"	height: 30px;\n"
"	padding: 5px 0;\n"
"	border: none;\n"
"}\n"
"")
        self.verticalLayout_5 = QVBoxLayout(self.icon_text_widget)
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.verticalLayout_5.setContentsMargins(0, 30, 0, 0)
        self.mainTitle_2 = QHBoxLayout()
        self.mainTitle_2.setSpacing(0)
        self.mainTitle_2.setObjectName(u"mainTitle_2")
        self.mainTitle_2.setContentsMargins(0, 0, 0, 0)
        self.menu_icon_text_btn = QPushButton(self.icon_text_widget)
        self.menu_icon_text_btn.setObjectName(u"menu_icon_text_btn")
        font1 = QFont()
        font1.setPointSize(18)
        font1.setBold(True)
        self.menu_icon_text_btn.setFont(font1)
        self.menu_icon_text_btn.setIcon(icon)
        self.menu_icon_text_btn.setIconSize(QSize(34, 34))
        self.menu_icon_text_btn.setCheckable(True)
        self.menu_icon_text_btn.setChecked(False)

        self.mainTitle_2.addWidget(self.menu_icon_text_btn)


        self.verticalLayout_5.addLayout(self.mainTitle_2)

        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setSpacing(10)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(-1, 35, -1, -1)
        self.dashboard_btn_2 = QPushButton(self.icon_text_widget)
        self.dashboard_btn_2.setObjectName(u"dashboard_btn_2")
        font2 = QFont()
        font2.setPointSize(14)
        font2.setBold(False)
        self.dashboard_btn_2.setFont(font2)
        self.dashboard_btn_2.setStyleSheet(u"QPushButton{\n"
"	padding: 5px 0 5px -47px;\n"
"}\n"
"\n"
"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	font-weight: bold;\n"
"	border-radius: 3px;\n"
"}\n"
"\n"
"QPushButton:hover{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}")
        self.dashboard_btn_2.setIcon(icon1)
        self.dashboard_btn_2.setIconSize(QSize(24, 24))
        self.dashboard_btn_2.setCheckable(True)
        self.dashboard_btn_2.setAutoExclusive(True)

        self.verticalLayout.addWidget(self.dashboard_btn_2)

        self.recognize_btn_2 = QPushButton(self.icon_text_widget)
        self.recognize_btn_2.setObjectName(u"recognize_btn_2")
        self.recognize_btn_2.setFont(font2)
        self.recognize_btn_2.setStyleSheet(u"QPushButton{\n"
"	padding: 5px 0 5px -53px;\n"
"}\n"
"\n"
"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	font-weight: bold;\n"
"	border-radius: 3px;\n"
"}\n"
"\n"
"QPushButton:hover{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}")
        self.recognize_btn_2.setIcon(icon2)
        self.recognize_btn_2.setIconSize(QSize(24, 24))
        self.recognize_btn_2.setCheckable(True)
        self.recognize_btn_2.setAutoExclusive(True)

        self.verticalLayout.addWidget(self.recognize_btn_2)

        self.teach_btn_2 = QPushButton(self.icon_text_widget)
        self.teach_btn_2.setObjectName(u"teach_btn_2")
        self.teach_btn_2.setFont(font2)
        self.teach_btn_2.setStyleSheet(u"QPushButton{\n"
"	padding: 5px 0 5px -87px;\n"
"}\n"
"\n"
"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	font-weight: bold;\n"
"	border-radius: 3px;\n"
"}\n"
"\n"
"QPushButton:hover{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}")
        self.teach_btn_2.setIcon(icon3)
        self.teach_btn_2.setIconSize(QSize(24, 24))
        self.teach_btn_2.setCheckable(True)
        self.teach_btn_2.setAutoExclusive(True)

        self.verticalLayout.addWidget(self.teach_btn_2)

        self.stt_btn_2 = QPushButton(self.icon_text_widget)
        self.stt_btn_2.setObjectName(u"stt_btn_2")
        self.stt_btn_2.setFont(font2)
        self.stt_btn_2.setStyleSheet(u"QPushButton{\n"
"	padding: 5px 0 5px -7px;\n"
"}\n"
"\n"
"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	font-weight: bold;\n"
"	border-radius: 3px;\n"
"}\n"
"\n"
"QPushButton:hover{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}")
        self.stt_btn_2.setIcon(icon4)
        self.stt_btn_2.setIconSize(QSize(24, 24))
        self.stt_btn_2.setCheckable(True)
        self.stt_btn_2.setAutoExclusive(True)

        self.verticalLayout.addWidget(self.stt_btn_2)


        self.verticalLayout_5.addLayout(self.verticalLayout)

        self.verticalSpacer = QSpacerItem(20, 434, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_5.addItem(self.verticalSpacer)

        self.verticalLayout_2 = QVBoxLayout()
        self.verticalLayout_2.setSpacing(20)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(-1, -1, -1, 15)
        self.settings_btn_2 = QPushButton(self.icon_text_widget)
        self.settings_btn_2.setObjectName(u"settings_btn_2")
        self.settings_btn_2.setFont(font2)
        self.settings_btn_2.setStyleSheet(u"QPushButton{\n"
"	padding: 5px 0 5px -72px;\n"
"}\n"
"\n"
"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	font-weight: bold;\n"
"	border-radius: 3px;\n"
"}\n"
"\n"
"QPushButton:hover{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}")
        self.settings_btn_2.setIcon(icon5)
        self.settings_btn_2.setIconSize(QSize(24, 24))
        self.settings_btn_2.setCheckable(True)
        self.settings_btn_2.setAutoExclusive(True)

        self.verticalLayout_2.addWidget(self.settings_btn_2)

        self.exit_btn_2 = QPushButton(self.icon_text_widget)
        self.exit_btn_2.setObjectName(u"exit_btn_2")
        self.exit_btn_2.setFont(font2)
        self.exit_btn_2.setStyleSheet(u"QPushButton{\n"
"	padding: 5px 0 5px -108px;\n"
"}\n"
"\n"
"QPushButton:checked{\n"
"	background-color: rgb(83, 92, 145);\n"
"	font-weight: bold;\n"
"	border-radius: 3px;\n"
"}\n"
"\n"
"QPushButton:hover{\n"
"	background-color: rgb(83, 92, 145);\n"
"	border-radius: 3px;\n"
"}")
        self.exit_btn_2.setIcon(icon6)
        self.exit_btn_2.setIconSize(QSize(24, 24))
        self.exit_btn_2.setCheckable(True)
        self.exit_btn_2.setAutoExclusive(True)

        self.verticalLayout_2.addWidget(self.exit_btn_2)


        self.verticalLayout_5.addLayout(self.verticalLayout_2)


        self.gridLayout.addWidget(self.icon_text_widget, 0, 1, 1, 1)

        self.page_layout_widget = QVBoxLayout()
        self.page_layout_widget.setObjectName(u"page_layout_widget")
        self.header_widget = QWidget(self.widget)
        self.header_widget.setObjectName(u"header_widget")
        self.header_widget.setMinimumSize(QSize(900, 73))
        self.header_widget.setMaximumSize(QSize(1200, 80))
        self.header_widget.setStyleSheet(u"QPushButton{\n"
"	border: none;\n"
"}\n"
"\n"
"")
        self.horizontalLayout_4 = QHBoxLayout(self.header_widget)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setSpacing(15)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(15, -1, 0, -1)
        self.hamb_btn = QPushButton(self.header_widget)
        self.hamb_btn.setObjectName(u"hamb_btn")
        icon7 = QIcon()
        icon7.addFile(u":/icons/menus.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.hamb_btn.setIcon(icon7)
        self.hamb_btn.setIconSize(QSize(29, 35))
        self.hamb_btn.setCheckable(True)

        self.horizontalLayout_2.addWidget(self.hamb_btn)

        self.verticalLayout_7 = QVBoxLayout()
        self.verticalLayout_7.setSpacing(0)
        self.verticalLayout_7.setObjectName(u"verticalLayout_7")
        self.verticalLayout_7.setContentsMargins(-1, 10, -1, 10)
        self.label_2 = QLabel(self.header_widget)
        self.label_2.setObjectName(u"label_2")
        font3 = QFont()
        font3.setPointSize(15)
        font3.setBold(True)
        self.label_2.setFont(font3)

        self.verticalLayout_7.addWidget(self.label_2)

        self.label_3 = QLabel(self.header_widget)
        self.label_3.setObjectName(u"label_3")
        font4 = QFont()
        font4.setPointSize(10)
        self.label_3.setFont(font4)

        self.verticalLayout_7.addWidget(self.label_3)


        self.horizontalLayout_2.addLayout(self.verticalLayout_7)


        self.horizontalLayout_3.addLayout(self.horizontalLayout_2)

        self.horizontalSpacer = QSpacerItem(360, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_3.addItem(self.horizontalSpacer)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(-1, -1, 25, -1)
        self.lineEdit = QLineEdit(self.header_widget)
        self.lineEdit.setObjectName(u"lineEdit")
        self.lineEdit.setMinimumSize(QSize(0, 31))
        self.lineEdit.setMaximumSize(QSize(16777215, 31))
        self.lineEdit.setStyleSheet(u"QLineEdit{\n"
"	padding-left: 20px;\n"
"	border: 1px solid #535C91;\n"
"	border-radius: 10px;\n"
"}")

        self.horizontalLayout.addWidget(self.lineEdit)

        self.label_4 = QLabel(self.header_widget)
        self.label_4.setObjectName(u"label_4")
        self.label_4.setMinimumSize(QSize(40, 40))
        self.label_4.setMaximumSize(QSize(40, 40))
        self.label_4.setPixmap(QPixmap(u":/icons/user.png"))
        self.label_4.setScaledContents(True)

        self.horizontalLayout.addWidget(self.label_4)


        self.horizontalLayout_3.addLayout(self.horizontalLayout)


        self.horizontalLayout_4.addLayout(self.horizontalLayout_3)


        self.page_layout_widget.addWidget(self.header_widget)

        self.main_screen_widget = QWidget(self.widget)
        self.main_screen_widget.setObjectName(u"main_screen_widget")
        self.main_screen_widget.setMinimumSize(QSize(900, 750))
        self.main_screen_widget.setMaximumSize(QSize(1200, 750))
        self.main_screen_widget.setStyleSheet(u"")
        self.stackedWidget = QStackedWidget(self.main_screen_widget)
        self.stackedWidget.setObjectName(u"stackedWidget")
        self.stackedWidget.setGeometry(QRect(0, 0, 901, 750))
        self.stackedWidget.setMinimumSize(QSize(900, 0))
        self.stackedWidget.setMaximumSize(QSize(16777215, 750))
        self.page = QWidget()
        self.page.setObjectName(u"page")
        self.label_7 = QLabel(self.page)
        self.label_7.setObjectName(u"label_7")
        self.label_7.setGeometry(QRect(390, 10, 181, 41))
        font5 = QFont()
        font5.setPointSize(25)
        self.label_7.setFont(font5)
        self.label_7.setLayoutDirection(Qt.LeftToRight)
        self.label_7.setStyleSheet(u"")
        self.label_7.setAlignment(Qt.AlignCenter)
        self.stackedWidget.addWidget(self.page)
        self.page_2 = QWidget()
        self.page_2.setObjectName(u"page_2")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.page_2.sizePolicy().hasHeightForWidth())
        self.page_2.setSizePolicy(sizePolicy)
        self.label = QLabel(self.page_2)
        self.label.setObjectName(u"label")
        self.label.setGeometry(QRect(390, 10, 181, 41))
        self.label.setFont(font5)
        self.label.setLayoutDirection(Qt.LeftToRight)
        self.label.setStyleSheet(u"")
        self.label.setAlignment(Qt.AlignCenter)
        self.stackedWidget.addWidget(self.page_2)
        self.page_3 = QWidget()
        self.page_3.setObjectName(u"page_3")
        self.label_5 = QLabel(self.page_3)
        self.label_5.setObjectName(u"label_5")
        self.label_5.setGeometry(QRect(390, 10, 181, 41))
        self.label_5.setFont(font5)
        self.label_5.setLayoutDirection(Qt.LeftToRight)
        self.label_5.setStyleSheet(u"")
        self.label_5.setAlignment(Qt.AlignCenter)
        self.letter_train_textbox = QLineEdit(self.page_3)
        self.letter_train_textbox.setObjectName(u"letter_train_textbox")
        self.letter_train_textbox.setGeometry(QRect(200, 350, 291, 31))
        self.letter_train_textbox.setMinimumSize(QSize(0, 31))
        self.letter_train_textbox.setMaximumSize(QSize(16777215, 31))
        self.letter_train_textbox.setFont(font)
        self.letter_train_textbox.setStyleSheet(u"QLineEdit{\n"
"	\n"
"	padding-left: 20px;\n"
"	border: 1px solid #9290C3;\n"
"	border-radius: 10px;\n"
"}")
        self.start_teach_btn = QPushButton(self.page_3)
        self.start_teach_btn.setObjectName(u"start_teach_btn")
        self.start_teach_btn.setGeometry(QRect(570, 350, 151, 31))
        self.start_teach_btn.setFont(font2)
        self.start_teach_btn.setStyleSheet(u"QPushButton{\n"
"	border: 1px solid #9290C3;\n"
"	border-radius: 10px;\n"
"}\n"
"\n"
"QPushButton:hover{\n"
"	color: #1B1A55;\n"
"	background-color: rgb(83, 92, 145);\n"
"}")
        self.stackedWidget.addWidget(self.page_3)
        self.page_4 = QWidget()
        self.page_4.setObjectName(u"page_4")
        self.label_6 = QLabel(self.page_4)
        self.label_6.setObjectName(u"label_6")
        self.label_6.setGeometry(QRect(370, 10, 251, 41))
        self.label_6.setFont(font5)
        self.label_6.setLayoutDirection(Qt.LeftToRight)
        self.label_6.setStyleSheet(u"")
        self.label_6.setAlignment(Qt.AlignCenter)
        self.stackedWidget.addWidget(self.page_4)
        self.page_5 = QWidget()
        self.page_5.setObjectName(u"page_5")
        self.label_8 = QLabel(self.page_5)
        self.label_8.setObjectName(u"label_8")
        self.label_8.setGeometry(QRect(370, 10, 251, 41))
        self.label_8.setFont(font5)
        self.label_8.setLayoutDirection(Qt.LeftToRight)
        self.label_8.setStyleSheet(u"")
        self.label_8.setAlignment(Qt.AlignCenter)
        self.stackedWidget.addWidget(self.page_5)

        self.page_layout_widget.addWidget(self.main_screen_widget)


        self.gridLayout.addLayout(self.page_layout_widget, 0, 2, 1, 1)

        MainWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(MainWindow)
        self.dashboard_btn_2.toggled.connect(self.dashboard_btn_1.setChecked)
        self.recognize_btn_2.toggled.connect(self.recognize_btn_1.setChecked)
        self.teach_btn_2.toggled.connect(self.teach_btn_1.setChecked)
        self.stt_btn_2.toggled.connect(self.stt_btn_1.setChecked)
        self.settings_btn_2.toggled.connect(self.settings_btn_1.setChecked)
        self.exit_btn_2.toggled.connect(self.exit_btn_1.setChecked)
        self.exit_btn_1.toggled.connect(MainWindow.close)
        self.exit_btn_2.toggled.connect(MainWindow.close)
        self.hamb_btn.toggled.connect(self.icon_text_widget.setHidden)
        self.hamb_btn.toggled.connect(self.icon_only_widget.setVisible)

        self.stackedWidget.setCurrentIndex(2)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.menu_icon_btn.setText("")
        self.dashboard_btn_1.setText("")
        self.recognize_btn_1.setText("")
        self.teach_btn_1.setText("")
        self.stt_btn_1.setText("")
        self.settings_btn_1.setText("")
        self.exit_btn_1.setText("")
        self.menu_icon_text_btn.setText(QCoreApplication.translate("MainWindow", u" SginIt AI", None))
        self.dashboard_btn_2.setText(QCoreApplication.translate("MainWindow", u"   Dashboard", None))
        self.recognize_btn_2.setText(QCoreApplication.translate("MainWindow", u"   Recognize", None))
        self.teach_btn_2.setText(QCoreApplication.translate("MainWindow", u"   Teach", None))
        self.stt_btn_2.setText(QCoreApplication.translate("MainWindow", u"   Speach To Text", None))
        self.settings_btn_2.setText(QCoreApplication.translate("MainWindow", u"   Settings", None))
        self.exit_btn_2.setText(QCoreApplication.translate("MainWindow", u"   Exit", None))
        self.hamb_btn.setText("")
        self.label_2.setText(QCoreApplication.translate("MainWindow", u"Hello, Guy", None))
        self.label_3.setText(QCoreApplication.translate("MainWindow", u"Welcome to your page", None))
        self.lineEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Search here...", None))
        self.label_4.setText("")
        self.label_7.setText(QCoreApplication.translate("MainWindow", u"Dashboard", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Recognize", None))
        self.label_5.setText(QCoreApplication.translate("MainWindow", u"Teach", None))
        self.letter_train_textbox.setText("")
        self.letter_train_textbox.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Enter letter (A-Z) to train", None))
        self.start_teach_btn.setText(QCoreApplication.translate("MainWindow", u"Start Train", None))
        self.label_6.setText(QCoreApplication.translate("MainWindow", u"Speach To Text", None))
        self.label_8.setText(QCoreApplication.translate("MainWindow", u"Settings", None))
    # retranslateUi

