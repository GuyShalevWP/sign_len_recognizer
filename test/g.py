import os
import cv2
import numpy as np
import mediapipe as mp

from utils.logging_utils import setup_logger
from utils.vision_utils import VisionUtils
from utils.examples_utils import ExampleManager

def collect_keypoints_cam(action_label: str, action_example_image_path: str, keypoints_directory: str):
    mediapipe_vision = VisionUtils()
    mediapipe_holistic = mp.solutions.holistic

    keypoints_directory = os.path.join(keypoints_directory) # Path for exported data, numpy arrays
    num_video_sequences = 30 # Number of sequences per action
    num_frames_per_sequence = 30 # Frames per sequence

    # Create required folders
    os.makedirs(keypoints_directory, exist_ok=True)

    example_manager = ExampleManager()
    action_example_image = example_manager.load_example_image(action_label, action_example_image_path)

    cap = cv2.VideoCapture(0)
    with mediapipe_holistic.Holistic(min_detection_confidence=0.3, min_tracking_confidence=0.3) as holistic:
        for video_sequence in range(1, num_video_sequences + 1):
            for frame_index in range(num_frames_per_sequence):
                ret, frame = cap.read()
                if not ret:
                    logger.error("Unable to read frame from webcam.")
                    break

                image, results = mediapipe_vision.mediapipe_detection(frame, holistic)

                mediapipe_vision.draw_styled_landmarks(image, results)

                example_manager.overlay_example_sign(image, action_example_image)

                if frame_index == 0:
                    cv2.putText(image, 'STARTING COLLECTION', (120, 200),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 4, cv2.LINE_AA)
                    cv2.putText(image, f'Collecting frames for {action_label} Video Number {video_sequence}', (15, 12),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
                    cv2.imshow('OpenCV Feed', image)
                    cv2.waitKey(500)
                else:
                    cv2.putText(image, f'Collecting frames for {action_label} Video Number {video_sequence}', (15, 12),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
                    cv2.imshow('OpenCV Feed', image)

                mediapipe_keypoints = mediapipe_vision.extract_keypoints(results)
                keypoints_file_path = os.path.join(keypoints_directory, action_label, str(video_sequence), f"{frame_index}.npy")
                np.save(keypoints_file_path, np.array(mediapipe_keypoints))

                if cv2.waitKey(10) & 0xFF == ord('q'):
                    cap.release()
                    cv2.destroyAllWindows()
                    return

    # Release resources
    cap.release()
    cv2.destroyAllWindows()