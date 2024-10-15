import os
import cv2

class ImageCollector:
    def __init__(self, data_dir='./data', number_of_classes=5, dataset_size=100):
        """
        Initializes the ImageCollector with a data directory, number of gesture classes, and dataset size.

        :param data_dir: Directory to store collected images.
        :param number_of_classes: Number of different gesture classes to collect.
        :param dataset_size: Number of images to collect per class.
        """
        self.data_dir = data_dir
        self.number_of_classes = number_of_classes
        self.dataset_size = dataset_size
        self.cap = cv2.VideoCapture(0)  # Start webcam feed
        
        # Create data directory if it doesn't exist
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def collect_images(self):
        """
        Collects images from the webcam for each class. Saves the images in the specified directory.
        """
        for j in range(self.number_of_classes):
            # Create a directory for the current class
            class_dir = os.path.join(self.data_dir, str(j))
            if not os.path.exists(class_dir):
                os.makedirs(class_dir)

            print(f'Collecting data for class {j}')
            
            # Wait for user to press 'q' to start collecting images
            while True:
                ret, frame = self.cap.read()
                cv2.putText(frame, 'Ready? Press "Q" ! :)', (100, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 255, 0), 3, cv2.LINE_AA)
                cv2.imshow('frame', frame)
                if cv2.waitKey(25) == ord('q'):
                    break

            # Capture and save images for the current class
            counter = 0
            while counter < self.dataset_size:
                ret, frame = self.cap.read()
                cv2.imshow('frame', frame)
                cv2.waitKey(25)
                cv2.imwrite(os.path.join(class_dir, f'{counter}.jpg'), frame)
                counter += 1

        # Release webcam and close windows when done
        self.cap.release()
        cv2.destroyAllWindows()
