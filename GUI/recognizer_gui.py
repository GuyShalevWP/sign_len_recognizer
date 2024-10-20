import cv2
from PyQt6.QtGui import QImage, QPixmap
from modules import GestureRecognizer

class RecognizerGUI:
    def __init__(self, main_window):
        self.main_window = main_window
        self.recognizer = None

    def start_recognition(self):
        """ Start gesture recognition and display the video feed """
        self.main_window.train_button.hide()
        self.main_window.recognize_button.hide()
        self.main_window.go_back_button.show()
        self.main_window.video_label.show()

        self.recognizer = GestureRecognizer()
        self.main_window.timer.start(30)

    def update_frame(self):
        """ Update video feed frame in the QLabel """
        if self.recognizer and self.recognizer.cap.isOpened():
            frame = self.recognizer.get_frame()
            if frame is not None:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = frame_rgb.shape
                bytes_per_line = ch * w
                q_image = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
                self.main_window.video_label.setPixmap(QPixmap.fromImage(q_image))

    def stop_recognition(self):
        """ Stop gesture recognition and go back to the main screen """
        self.main_window.timer.stop()

        if self.recognizer and self.recognizer.cap.isOpened():
            self.recognizer.cap.release()

        self.main_window.video_label.clear()
        self.main_window.video_label.hide()
