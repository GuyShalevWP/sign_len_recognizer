"""
Opens the webcam, displays an example sign image in the frame, and captures labeled PNG images.
Press "Space" to start a countdown, then capture a set number of images saved with timestamps.
"""
import time
from pathlib import Path
import cv2

from utils.image_utils import load_example_image, overlay_example_sign

class CollectImages:
    def __init__(self, label_indx, label_name, example_image_path='media/sign_lan/eng/images'):
        """
        Initializes the CollectImages class to capture images for a specified label and loads
        an example image to be displayed in the capture frame.

        :param label_indx: The label or category index for which images are being captured.
        :param example_image_path: Path to the folder containing example images.
        """
        self.images_dir = './data/images/eng'  # Base directory for storing images
        self.label_dir = label_indx  # The specific label folder for storing images
        self.label_name = label_name  # Label name for loading example image
        self.dataset_size = 100  # Number of images to capture for each label
        self.example_image_path = example_image_path  # Path to example images folder

        # Define the output directory for the label's images and create it if it doesn't exist
        self.output_dir = Path(f"{self.images_dir}/{self.label_dir}")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Load the example image once at initialization to avoid reloading it each frame
        self.example_image = load_example_image(self.label_name,self.example_image_path)

    def capture_images(self):
        """
        Captures images from the webcam, overlays an example image in the top-left, 
        and saves captured images in the specified label directory.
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

            # Use the utility function to overlay the example image
            overlay_example_sign(frame, self.example_image)

            # Display prompt text on the frame
            cv2.putText(frame, "Press Space to start", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.imshow("Frame", frame)  # Show the frame in a window

            key = cv2.waitKey(1) & 0xFF  # Check for key press
            if key == ord(' '):  # If Space is pressed, start countdown and capture
                # Countdown from 3 to allow user preparation
                for i in range(3, 0, -1):
                    start_time = time.time()
                    while time.time() - start_time < 1:
                        ret, frame = cap.read()  # Capture a countdown frame from the webcam
                        if not ret:
                            print("Error: Failed to capture image from webcam.")
                            break
                        # Use the utility function to overlay the example image
                        overlay_example_sign(frame, self.example_image)
                        # Display countdown number on the frame
                        cv2.putText(frame, f"Get ready: {i}", (20, 200), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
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
                    # Overlay the example image in the top left corner during capture
                    if self.example_image is not None:
                        overlay_example_sign(frame, self.example_image)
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
