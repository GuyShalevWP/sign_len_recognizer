import os
import cv2
import numpy as np
import mediapipe as mp

from utils.logging_utils import setup_logger
from config.config_utils import Config, ConfigManager
from utils.vision_utils import VisionUtils

logger = setup_logger(__name__)

def extract_keypoints(results):
    """Extract keypoints from mediapipe results."""
    pose = np.array([[res.x, res.y, res.z, res.visibility] for res in results.pose_landmarks.landmark]).flatten() if results.pose_landmarks else np.zeros(33 * 4)
    face = np.array([[res.x, res.y, res.z] for res in results.face_landmarks.landmark]).flatten() if results.face_landmarks else np.zeros(468 * 3)
    lh = np.array([[res.x, res.y, res.z] for res in results.left_hand_landmarks.landmark]).flatten() if results.left_hand_landmarks else np.zeros(21 * 3)
    rh = np.array([[res.x, res.y, res.z] for res in results.right_hand_landmarks.landmark]).flatten() if results.right_hand_landmarks else np.zeros(21 * 3)
    return np.concatenate([pose, face, lh, rh])

def collect_keypoints(config_file_path: str):
    config_manager = ConfigManager(config_file_path)
    config: Config = config_manager.load_config()
    vision = VisionUtils()
    mp_holistic = mp.solutions.holistic


    # Path for exported data, numpy arrays
    DATA_PATH = os.path.join('MP_Data')
    # Actions that we try to detect
    actions = np.array(['hello', 'thanks', 'iloveyou'])
    # Number of sequences per action
    num_sequences = 30
    # Frames per sequence
    sequence_length = 30
    # Starting folder index
    start_folder = 30

    # Ensure the main directory exists
    if not os.path.exists(DATA_PATH):
        os.makedirs(DATA_PATH)

    # Create folders for each action if not already present
    for action in actions:
        action_path = os.path.join(DATA_PATH, action)
        if not os.path.exists(action_path):
            os.makedirs(action_path)

        for sequence in range(start_folder, start_folder + num_sequences):
            sequence_path = os.path.join(action_path, str(sequence))
            if not os.path.exists(sequence_path):
                os.makedirs(sequence_path)

    # Open the webcam
    cap = cv2.VideoCapture(0)
    # Set up the Mediapipe model
    with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
        # Loop through actions
        for action in actions:
            # Loop through sequences
            for sequence in range(start_folder, start_folder + num_sequences):
                sequence_path = os.path.join(action_path, str(sequence))
                # Loop through frames in a sequence
                for frame_num in range(sequence_length):
                    # Capture a frame
                    ret, frame = cap.read()
                    if not ret:
                        print("Error: Unable to read frame from webcam.")
                        break

                    # Perform Mediapipe detection
                    image, results = vision.mediapipe_detection(frame, holistic)

                    # Draw landmarks on the frame
                    vision.draw_styled_landmarks(image, results)

                    # Display collection progress
                    if frame_num == 0:
                        cv2.putText(image, 'STARTING COLLECTION', (120, 200),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 4, cv2.LINE_AA)
                        cv2.putText(image, f'Collecting frames for {action} Video Number {sequence}', (15, 12),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
                        cv2.imshow('OpenCV Feed', image)
                        cv2.waitKey(500)
                    else:
                        cv2.putText(image, f'Collecting frames for {action} Video Number {sequence}', (15, 12),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
                        cv2.imshow('OpenCV Feed', image)

                    # Extract and save keypoints
                    keypoints = extract_keypoints(results)
                    npy_path = os.path.join(DATA_PATH, action, str(sequence), str(frame_num))
                    np.save(npy_path, keypoints)

                    # Break if 'q' is pressed
                    if cv2.waitKey(10) & 0xFF == ord('q'):
                        cap.release()
                        cv2.destroyAllWindows()
                        return

    # Release resources
    cap.release()
    cv2.destroyAllWindows()
