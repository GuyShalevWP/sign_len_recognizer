import os
import cv2

class ImageCollector:
    def __init__(self, data_dir='./data', number_of_classes=5, dataset_size=100):
        self.data_dir = data_dir
        self.number_of_classes = number_of_classes
        self.dataset_size = dataset_size
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def collect_images(self):
        cap = cv2.VideoCapture(0)
        for j in range(self.number_of_classes):
            class_dir = os.path.join(self.data_dir, str(j))
            if not os.path.exists(class_dir):
                os.makedirs(class_dir)

            print(f'Collecting data for class {j}')
            while True:
                ret, frame = cap.read()
                cv2.putText(frame, 'Ready? Press "Q"!', (100, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 255, 0), 3, cv2.LINE_AA)
                cv2.imshow('frame', frame)
                if cv2.waitKey(25) == ord('q'):
                    break

            counter = 0
            while counter < self.dataset_size:
                ret, frame = cap.read()
                cv2.imshow('frame', frame)
                cv2.imwrite(os.path.join(class_dir, f'{counter}.jpg'), frame)
                counter += 1

        cap.release()
        cv2.destroyAllWindows()
