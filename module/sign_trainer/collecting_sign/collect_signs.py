import os
import cv2
import numpy as np
import mediapipe as mp

from utils.logging_utils import setup_logger
from utils.vision_utils import VisionUtils
from utils.examples_utils import ExampleManager

logger = setup_logger(__name__)

class SignCollector:
    def __init__(self, landmarks_file_path: str, example_image_path: str):
        self.landmarks_file_path = landmarks_file_path
        self.example_image_path = example_image_path
        self.vision = VisionUtils()
        self.mp_holistic = mp.solutions.holistic
        self.example_manager = ExampleManager()
        self.running = False

    def load_example_image(self, label_name: str):
        """
        Load the example image for overlaying during keypoint collection.
        """
        return self.example_manager.load_example_image(label_name, self.example_image_path)

    def countdown_timer(self, seconds: int, on_update):
        """
        Executes a countdown for the specified duration and calls `on_update` with the remaining seconds.
        """
        for i in range(seconds, 0, -1):
            on_update(i)  # Notify GUI with the remaining time
            cv2.waitKey(1000)

    def collect_keypoints(self, label_name: str, on_update_frame):
        """
        Core logic for collecting keypoints from the webcam.
        Calls `on_update_frame` to notify the GUI with each updated frame.
        """
        landmarks_dir = os.path.join(self.landmarks_file_path, label_name)
        num_sequences = 30  # Number of sequences per action
        sequence_length = 30  # Frames per sequence

        # Create required folders
        os.makedirs(landmarks_dir, exist_ok=True)

        # Open the webcam
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            logger.error("Unable to access the webcam.")
            return

        example_image = self.load_example_image(label_name)

        with self.mp_holistic.Holistic(min_detection_confidence=0.3, min_tracking_confidence=0.3) as holistic:
            self.running = True
            for sequence in range(1, num_sequences + 1):  # Loop through sequences
                if not self.running:
                    break

                sequence_dir = os.path.join(landmarks_dir, str(sequence))
                os.makedirs(sequence_dir, exist_ok=True)

                for frame_num in range(sequence_length):  # Loop through frames in a sequence
                    ret, frame = cap.read()  # Capture a frame
                    if not ret or not self.running:
                        logger.error("Unable to read frame from webcam.")
                        self.running = False
                        break

                    # Perform Mediapipe detection
                    results = self.vision.mediapipe_detection(frame, holistic)

                    # Visualize landmarks on the frame
                    frame_with_landmarks = self.vision.visualize_detection(frame, results)
                    self.vision.draw_styled_landmarks(frame_with_landmarks, results)

                    # Overlay the example image
                    self.example_manager.overlay_example_sign(frame_with_landmarks, example_image)

                    # Notify GUI with the updated frame
                    on_update_frame(frame_with_landmarks, sequence, frame_num)

                    # Extract and save keypoints
                    keypoints = self.vision.extract_keypoints(results)
                    npy_path = os.path.join(sequence_dir, f"{frame_num}.npy")
                    np.save(npy_path, np.array(keypoints))

                    # Exit condition for stopping the collection
                    if cv2.waitKey(10) & 0xFF == ord('q'):
                        self.running = False
                        break

        cap.release()

    def stop(self):
        """
        Stops the keypoint collection process.
        """
        self.running = False
