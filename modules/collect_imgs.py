from utils.camera.camera_utils import find_working_camera
import os
import cv2

class ImageCollector:
    def __init__(self, data_dir='./data', dataset_size=100):
        """
        Initializes the ImageCollector with a data directory and dataset size.

        :param data_dir: Directory to store collected images.
        :param dataset_size: Number of images to collect per class.
        """
        self.data_dir = data_dir
        self.dataset_size = dataset_size
        self.cap = find_working_camera()

        # Checks if camera was found
        if not self.cap:
            print("Couldn't find any camera. Check if the camera is connected.")
            return

        # Create data directory if it doesn't exist
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def collect_images(self, class_number):
        """
        Collects images from the webcam for the specified class.
        :param class_number: The numeric class (label) to collect images for.
        """
        # Create a directory for the specified class
        class_dir = os.path.join(self.data_dir, str(class_number))
        if not os.path.exists(class_dir):
            os.makedirs(class_dir)

        print(f'Collecting data for class {class_number}')

        # Wait for user to press 'q' to start collecting images
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("Failed to capture image from webcam.")
                break

            # Display a message on the frame
            cv2.putText(frame, f'Ready to collect for class {class_number}. Press "Q" to start!', 
                        (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)

            # Show the frame and wait for 'q' to start collecting images
            cv2.imshow('frame', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # Capture and save images for the specified class
        counter = 0
        while counter < self.dataset_size:
            ret, frame = self.cap.read()
            if not ret:
                print("Failed to capture image from webcam.")
                break

            # Display the live video feed and capture frames
            cv2.imshow('frame', frame)
            cv2.waitKey(25)  # Wait for 25ms between frames

            # Save the captured image to the corresponding class directory
            image_path = os.path.join(class_dir, f'{counter}.jpg')
            cv2.imwrite(image_path, frame)
            counter += 1

        print(f"Finished collecting {self.dataset_size} images for class {class_number}.")

        # Release webcam and close OpenCV windows when done
        self.cap.release()
        cv2.destroyAllWindows()
