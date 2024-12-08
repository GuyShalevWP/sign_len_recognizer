"""A utility class for Mediapipe detection and styled landmark drawing."""

import cv2
import mediapipe as mp
import numpy as np

from utils.logging_utils import setup_logger

class VisionUtils:
    def __init__(self) -> None:
        """Initialize the VisionUtils class with Mediapipe and logging utilities."""
        self.logger = setup_logger(name=__name__)

        self.mp_holistic = mp.solutions.holistic
        self.mp_drawing = mp.solutions.drawing_utils

    def get_holistic_model(self, min_detection_confidence=0.5, min_tracking_confidence=0.5):
        """
        Initializes and returns a Mediapipe holistic model instance.

        Parameters
        ----------
        min_detection_confidence: Minimum confidence value ([0.0, 1.0]) for detection to be considered successful.
        min_tracking_confidence: Minimum confidence value ([0.0, 1.0]) for tracking to be considered successful.

        Returns
        ----------
        A Mediapipe holistic model instance.
        """
        return self.mp_holistic.Holistic(
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )    

    def mediapipe_detection(self, image: np.ndarray, model) -> object | None:
        """
        Prepare image for Mediapipe detection and process it.

        Parameters
        ----------
        image: The input image in BGR format to be processed by Mediapipe.
        model: The Mediapipe holistic model instance to process the image.

        Returns
        ----------
        The processed results from Mediapipe.
        """
        try:
            self.logger.debug("Starting Mediapipe detection.")
            # Convert BGR to RGB for Mediapipe
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            rgb_image.flags.writeable = False
            results = model.process(rgb_image)
            return results
        except Exception as e:
            self.logger.error(f"Error during Mediapipe detection: {e}")
            return None

    def visualize_detection(self, image: np.ndarray, results: object | None) -> np.ndarray:
        """
        Visualize Mediapipe detection results on the input image.

        Parameters
        ----------
        image: The input image in RGB format to overlay detection results.
        results: The detection results to be visualized on the image.

        Returns
        ----------
        The image with landmarks drawn in BGR format, or the original image if results are None.
        """
        # Convert RGB to BGR for OpenCV visualization
        if results is None:
            self.logger.warning("Cannot visualize detection: No results provided.")
            return image
        
        try:
            self.logger.debug("Starting visualization of detection results.")
            # Convert RGB to BGR for OpenCV visualization
            bgr_image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            self.draw_styled_landmarks(bgr_image, results)
            return bgr_image
        except Exception as e:
            self.logger.error(f"Error during visualization: {e}")
            return image

    def extract_keypoints(self, results: object | None) -> np.ndarray:
        """
        Extract keypoints from Mediapipe detection results.

        Parameters
        ----------
        results: The Mediapipe detection results containing pose, face, and hand landmarks.

        Returns
        ----------
        A flattened array of concatenated keypoints for pose, face, left hand, and right hand.
        If no landmarks are detected, returns a zero-filled array.
        """
        pose = np.array(
            [[res.x, res.y, res.z, res.visibility] for res in results.pose_landmarks.landmark]
        ).flatten() if results.pose_landmarks else np.zeros(33 * 4)

        face = np.array(
            [[res.x, res.y, res.z] for res in results.face_landmarks.landmark]
        ).flatten() if results.face_landmarks else np.zeros(468 * 3)

        lh = np.array(
            [[res.x, res.y, res.z] for res in results.left_hand_landmarks.landmark]
        ).flatten() if results.left_hand_landmarks else np.zeros(21 * 3)

        rh = np.array(
            [[res.x, res.y, res.z] for res in results.right_hand_landmarks.landmark]
        ).flatten() if results.right_hand_landmarks else np.zeros(21 * 3)

        return np.concatenate([pose, face, lh, rh])

    def draw_styled_landmarks(self, image: np.ndarray, results: object) -> None:
        """
        Draw styled landmarks on the input image based on detection results.

        Parameters
        ----------
        image: The input image in BGR format to draw the landmarks on.
        results: The Mediapipe detection results containing pose, face, and hand landmarks.

        This method updates the input image in place with the drawn landmarks.
        """
        styles = {
            "face": [(80, 110, 10), (80, 256, 121)],
            "pose": [(80, 22, 10), (80, 44, 121)],
            "left_hand": [(121, 22, 76), (121, 44, 250)],
            "right_hand": [(245, 117, 66), (245, 66, 230)],
        }

        self.mp_drawing.draw_landmarks(
            image, results.face_landmarks, self.mp_holistic.FACEMESH_TESSELATION,
            self.mp_drawing.DrawingSpec(color=styles["face"][0], thickness=1, circle_radius=1),
            self.mp_drawing.DrawingSpec(color=styles["face"][1], thickness=1, circle_radius=1)
        )
        self.mp_drawing.draw_landmarks(
            image, results.pose_landmarks, self.mp_holistic.POSE_CONNECTIONS,
            self.mp_drawing.DrawingSpec(color=styles["pose"][0], thickness=2, circle_radius=4),
            self.mp_drawing.DrawingSpec(color=styles["pose"][1], thickness=2, circle_radius=2)
        )
        self.mp_drawing.draw_landmarks(
            image, results.left_hand_landmarks, self.mp_holistic.HAND_CONNECTIONS,
            self.mp_drawing.DrawingSpec(color=styles["left_hand"][0], thickness=2, circle_radius=4),
            self.mp_drawing.DrawingSpec(color=styles["left_hand"][1], thickness=2, circle_radius=2)
        )
        self.mp_drawing.draw_landmarks(
            image, results.right_hand_landmarks, self.mp_holistic.HAND_CONNECTIONS,
            self.mp_drawing.DrawingSpec(color=styles["right_hand"][0], thickness=2, circle_radius=4),
            self.mp_drawing.DrawingSpec(color=styles["right_hand"][1], thickness=2, circle_radius=2)
        )