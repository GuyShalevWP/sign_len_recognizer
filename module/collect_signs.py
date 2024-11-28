import os
import cv2
import numpy as np
import mediapipe as mp

from utils.logging_utils import setup_logger
from utils.vision_utils import VisionUtils
from utils.examples_utils import ExampleManager


logger = setup_logger(__name__)

def countdown_timer(cap, text="Starting in"):
    """
    Displays a countdown (3, 2, 1) on the video feed without freezing it.
    """
    for i in range(3, 0, -1):
        start_time = cv2.getTickCount()  # Track start time for countdown duration
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.error("Unable to read frame from webcam.")
                return

            # Display countdown text
            cv2.putText(frame, f'{text} {i}', (200, 200),
                        cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 4, cv2.LINE_AA)
            cv2.imshow('OpenCV Feed', frame)

            # Break after approximately 1 second
            elapsed_time = (cv2.getTickCount() - start_time) / cv2.getTickFrequency()
            if elapsed_time >= 1:
                break

            # Exit early if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                cap.release()
                cv2.destroyAllWindows()
                exit()

def collect_keypoints_cam(label_name: str, example_image_path: str, landmarks_file_path: str):
    vision = VisionUtils()
    mp_holistic = mp.solutions.holistic

    landmarks_dir = os.path.join(landmarks_file_path)  # Path for exported data, numpy arrays
    num_sequences = 30  # Number of sequences per action
    sequence_length = 30  # Frames per sequence

    # Create required folders
    os.makedirs(landmarks_dir, exist_ok=True)

    cp = ExampleManager()
    example_image = cp.load_example_image(label_name, example_image_path)

    # Open the webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        logger.error("Unable to access the webcam.")
        return

    with mp_holistic.Holistic(min_detection_confidence=0.3, min_tracking_confidence=0.3) as holistic:
        # Prompt the user to press SPACE before starting
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.error("Unable to read frame from webcam.")
                break

            # Display prompt to start recording
            cv2.putText(frame, 'Press SPACE to start recording', (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2, cv2.LINE_AA)
            cv2.imshow('OpenCV Feed', frame)

            # Check if "space" is pressed
            if cv2.waitKey(1) & 0xFF == ord(' '):
                break

        countdown_timer(cap, text="Starting in")

        # Start collecting sequences
        for sequence in range(1, num_sequences + 1):  # Loop through sequences
            sequence_dir = os.path.join(landmarks_dir, label_name, str(sequence))
            try:
                os.makedirs(sequence_dir, exist_ok=True)
            except OSError as e:
                logger.error(f"Error creating directory {sequence_dir}: {e}")
                break

            for frame_num in range(sequence_length):  # Loop through frames in a sequence
                ret, frame = cap.read()  # Capture a frame
                if not ret:
                    logger.error("Unable to read frame from webcam.")
                    break

                # Perform Mediapipe detection
                results = vision.mediapipe_detection(frame, holistic)

                # Visualize landmarks on the frame if needed
                frame_with_landmarks = vision.visualize_detection(frame, results)

                # Draw landmarks on the frame
                vision.draw_styled_landmarks(frame_with_landmarks, results)

                # Overlay the example image
                cp.overlay_example_sign(frame_with_landmarks, example_image)

                # Display collection progress
                if frame_num == 0:
                    cv2.putText(frame_with_landmarks, 'STARTING COLLECTION', (120, 200),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 4, cv2.LINE_AA)
                cv2.putText(frame_with_landmarks, f'Collecting frames for {label_name} Video Number {sequence}', (15, 12),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
                cv2.imshow('OpenCV Feed', frame_with_landmarks)

                # Extract and save keypoints
                keypoints = vision.extract_keypoints(results)
                npy_path = os.path.join(sequence_dir, f"{frame_num}.npy")
                np.save(npy_path, np.array(keypoints))

                # Break if 'q' is pressed
                if cv2.waitKey(10) & 0xFF == ord('q'):
                    cap.release()
                    cv2.destroyAllWindows()
                    return

            # Countdown before starting the next sequence
            if sequence < num_sequences:
                countdown_timer(cap, text="Next sequence in")

    # Release resources
    cap.release()
    cv2.destroyAllWindows()

