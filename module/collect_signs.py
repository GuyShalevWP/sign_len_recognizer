import os
import cv2
import numpy as np
import mediapipe as mp

from utils.caption_utils import CaptionManager
from utils.logging_utils import setup_logger
from utils.vision_utils import VisionUtils

logger = setup_logger(__name__)

def extract_keypoints(results):
    """Extract keypoints from mediapipe results."""
    pose = np.array([[res.x, res.y, res.z, res.visibility] for res in results.pose_landmarks.landmark]).flatten() if results.pose_landmarks else np.zeros(33 * 4)
    face = np.array([[res.x, res.y, res.z] for res in results.face_landmarks.landmark]).flatten() if results.face_landmarks else np.zeros(468 * 3)
    lh = np.array([[res.x, res.y, res.z] for res in results.left_hand_landmarks.landmark]).flatten() if results.left_hand_landmarks else np.zeros(21 * 3)
    rh = np.array([[res.x, res.y, res.z] for res in results.right_hand_landmarks.landmark]).flatten() if results.right_hand_landmarks else np.zeros(21 * 3)
    return np.concatenate([pose, face, lh, rh])

def create_landmarks_folders(landmarks_dir: str, label_index: int, num_sequences: int) -> None:
    """
    Create folders for the given label index and sequences if not already present.

    Parameters
    ----------
    landmarks_dir : The base directory for storing landmarks.
    label_index : The index of the label (sign) to create folders for.
    num_sequences : Number of sequences to create for the label.
    """
    label_path = os.path.join(landmarks_dir, str(label_index))
    os.makedirs(label_path, exist_ok=True)  # Create label directory if not exists

    for sequence in range(1, num_sequences + 1):  # Sequence folders start from 1
        sequence_path = os.path.join(label_path, str(sequence))
        os.makedirs(sequence_path, exist_ok=True)  # Create sequence directory if not exists

def collect_keypoints_cam(label_index: int, label_name: str, example_image_path: str, landmarks_file_path: str):
    vision = VisionUtils()
    imer = CaptionManager()
    mp_holistic = mp.solutions.holistic


    # Path for exported data, numpy arrays
    landmarks_dir = os.path.join(landmarks_file_path)
    # Actions that we try to detect
    actions = np.array([label_name])
    # Number of sequences per action
    num_sequences = 30
    # Frames per sequence
    sequence_length = 30

    # Create required folders
    create_landmarks_folders(
        landmarks_dir=landmarks_dir,
        label_index=label_index,
        num_sequences=num_sequences
    )

    # Open the webcam
    cap = cv2.VideoCapture(0)
    # Set up the Mediapipe model
    with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
        # Loop through sequences
        for sequence in range(1, num_sequences + 1):
            # Loop through frames in a sequence
            for frame_num in range(sequence_length):
                # Capture a frame
                ret, frame = cap.read()
                if not ret:
                    logger.error("Unable to read frame from webcam.")
                    break

                # Perform Mediapipe detection
                image, results = vision.mediapipe_detection(frame, holistic)

                # Draw landmarks on the frame
                vision.draw_styled_landmarks(image, results)

                # Display collection progress
                if frame_num == 0:
                    cv2.putText(image, 'STARTING COLLECTION', (120, 200),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 4, cv2.LINE_AA)
                    cv2.putText(image, f'Collecting frames for {label_name} Video Number {sequence}', (15, 12),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
                    cv2.imshow('OpenCV Feed', image)
                    cv2.waitKey(500)
                else:
                    cv2.putText(image, f'Collecting frames for {label_name} Video Number {sequence}', (15, 12),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
                    cv2.imshow('OpenCV Feed', image)

                # Extract and save keypoints
                keypoints = extract_keypoints(results)
                npy_path = os.path.join(landmarks_dir, label_name, str(sequence), f"{frame_num}.npy")
                np.save(npy_path, keypoints)

                # Break if 'q' is pressed
                if cv2.waitKey(10) & 0xFF == ord('q'):
                    cap.release()
                    cv2.destroyAllWindows()
                    return

    # Release resources
    cap.release()
    cv2.destroyAllWindows()
