"""
Opens the webcam, displays an example sign image in the frame, and captures labeled PNG images.
Press "Space" to start a countdown, then capture a set number of images saved with timestamps.
"""
import time
from pathlib import Path
import cv2

from utils.caption_utils import CaptionManager

def capture_sign_images(label_index: int, label_name: str, example_image_path: str) -> bool | None:
    """
    Captures images from the webcam for a specific label, overlays an example image in the frame,
    and saves captured images with timestamps in the specified directory.

    :param label_index: The label or category index for which images are being captured.
    :param label_name: The name of the label to load the example image.
    :param example_image_path: Path to the folder containing example images.
    """
    imer = CaptionManager()
    dataset_size = 100
    images_dir = Path('./data/media')
    output_dir = images_dir / str(label_index)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load the example image
    example_image = imer.load_example_image(label_name, example_image_path)

    # Open the webcam for capturing images
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    print("Collecting images for the static sign...")

    while True:
        ret, frame = cap.read()  # Capture a frame from the webcam
        if not ret:
            print("Error: Failed to capture image from webcam.")
            break

        # Overlay the example image onto the frame
        imer.overlay_example_sign(frame, example_image)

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
                    imer.overlay_example_sign(frame, example_image)
                    cv2.putText(frame, f"Get ready: {i}", (20, 200), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
                    cv2.imshow("Frame", frame)
                    cv2.waitKey(1)
                if not ret:
                    break

            # Start capturing images after countdown
            for i in range(dataset_size):
                ret, frame = cap.read()
                if not ret:
                    print("Error: Failed to capture image from webcam.")
                    break
                # Overlay the example image
                imer.overlay_example_sign(frame, example_image)

                # Generate a unique filename using the timestamp
                filename = output_dir / f"{label_index}_{int(time.time() * 1000)}.png"
                cv2.imshow("Frame", frame)
                cv2.waitKey(25)  # Short delay between captures
                cv2.imwrite(str(filename), frame)  # Save the captured image

            print("Capture complete!")
            break  # Exit the loop after capturing the specified number of images

    # Release resources and close windows
    cap.release()
    cv2.destroyAllWindows()
    return True
