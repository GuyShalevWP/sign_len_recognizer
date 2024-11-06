# module/collect_images.py

import cv2
import time
from pathlib import Path

class CollectImages:
    def __init__(self, label_indx):
        """
        Initializes the CollectImages class to capture images for a specified label.

        :param label: The label or category for which images are being captured.
        """
        self.images_dir = './data/images/eng'  # Base directory for storing images
        self.label_dir = label_indx  # The specific label folder for storing images
        self.dataset_size = 100  # Number of images to capture for each label

        # Define the output directory for the label's images
        self.output_dir = Path(f"{self.images_dir}/{self.label_dir}")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def capture_images(self):
        """
        Captures images from the webcam and saves them in the specified label directory.
        """
        cap = cv2.VideoCapture(0)  # Open the webcam for capturing images
        if not cap.isOpened():
            print("Error: Could not open webcam.")
            return

        while True:
            ret, frame = cap.read()  # Capture a frame from the webcam
            if not ret:
                print("Error: Failed to capture image from webcam.")
                break
            
            # Display prompt on frame
            cv2.putText(frame, "Press Space to start", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.imshow("Frame", frame)  # Show the frame in a window

            key = cv2.waitKey(1) & 0xFF  # Check for key press
            if key == ord(' '):  # If Space is pressed, start countdown and capture
                # Countdown from 3 to allow user preparation
                for i in range(3, 0, -1):
                    start_time = time.time()
                    while time.time() - start_time < 1:
                        ret, frame = cap.read()  # Capture the countdown frame
                        if not ret:
                            print("Error: Failed to capture image from webcam.")
                            break
                        # Display countdown number
                        cv2.putText(frame, f"Get ready: {i}", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
                        cv2.imshow("Frame", frame)
                        cv2.waitKey(1)
                    if not ret:
                        break

                # Start capturing images after countdown
                for i in range(self.dataset_size):
                    ret, frame = cap.read()  # Capture a frame from the webcam
                    if not ret:
                        print("Error: Failed to capture image from webcam.")
                        break
                    # Generate a unique filename using the timestamp
                    filename = f"{self.output_dir}/{self.label_dir}_{int(time.time() * 1000)}.png"
                    cv2.imshow("Frame", frame)  # Show the frame
                    cv2.waitKey(25)  # Short delay between captures
                    cv2.imwrite(filename, frame)  # Save the captured image

                print("Capture complete!")
                break  # Exit the loop after capturing the specified number of images

        # Release resources and close windows
        cap.release()
        cv2.destroyAllWindows()
