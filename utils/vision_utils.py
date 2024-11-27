import cv2
import mediapipe as mp
import numpy as np

class VisionUtils:
    """A utility class for Mediapipe detection and styled landmark drawing."""
    def __init__(self):
        self.mp_holistic = mp.solutions.holistic
        self.mp_drawing = mp.solutions.drawing_utils

    def mediapipe_detection(self, image, model):
        """
        Prepare image for Mediapipe detection and process it.
        """
        # Convert BGR to RGB for Mediapipe
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        rgb_image.flags.writeable = False
        results = model.process(rgb_image)
        return results  # Return just the results

    def visualize_detection(self, image, results):
        """
        Visualize Mediapipe detection on the original image.
        """
        # Convert RGB to BGR for OpenCV visualization
        bgr_image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        self.draw_styled_landmarks(bgr_image, results)
        return bgr_image

    def extract_keypoints(self, results):
        """Extract keypoints from mediapipe results."""
        pose = np.array([[res.x, res.y, res.z, res.visibility] for res in results.pose_landmarks.landmark]).flatten() if results.pose_landmarks else np.zeros(33 * 4)
        face = np.array([[res.x, res.y, res.z] for res in results.face_landmarks.landmark]).flatten() if results.face_landmarks else np.zeros(468 * 3)
        lh = np.array([[res.x, res.y, res.z] for res in results.left_hand_landmarks.landmark]).flatten() if results.left_hand_landmarks else np.zeros(21 * 3)
        rh = np.array([[res.x, res.y, res.z] for res in results.right_hand_landmarks.landmark]).flatten() if results.right_hand_landmarks else np.zeros(21 * 3)
        return np.concatenate([pose, face, lh, rh])

    def draw_styled_landmarks(self, image, results) -> None:
        """Draw styled landmarks on an image."""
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