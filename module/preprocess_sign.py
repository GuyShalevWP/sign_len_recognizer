"""
Takes media (images/videos) from the data folder and converts them to a dataset.
"""
import os
import pickle
import cv2
import mediapipe as mp

from utils.caption_utils import CaptionManager


class PreprocessSign:
    def __init__(self, landmarks_file_path: str) -> None:
        """
        Initializes the PreprocessSign class with the directory of media and the path to save the landmarks.

        :param landmarks_file_path: Path to the pickle file for saving processed landmarks and labels.
        """
        self.media_dir: str = './data/media'
        self.landmarks_file_path: str = landmarks_file_path
        
        # Initialize MediaPipe solutions
        self.mp_hands = mp.solutions.hands
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_pose = mp.solutions.pose

        self.hands = self.mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)
        self.dynamic_hands = self.mp_hands.Hands(static_image_mode=False, min_detection_confidence=0.3)
        self.face_mesh = self.mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, min_detection_confidence=0.5)
        self.pose = self.mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5)

        self.data: list[list[float]] = []
        self.labels: list[int] = []
        self.data, self.labels = self.load_existing_dataset()

    def load_existing_dataset(self) -> tuple[list[list[float]], list[int]]:
        """
        Load the existing dataset from the pickle file if it exists.
        Otherwise, return empty lists for data and labels.
        """
        if os.path.exists(self.landmarks_file_path):
            with open(self.landmarks_file_path, 'rb') as f:
                dataset = pickle.load(f)
                return dataset['data'], dataset['labels']
        else:
            return [], []

    def extract_st_landmarks(self) -> None:
        """
        Processes static images to extract hand landmarks and label data,
        and saves the updated dataset to the landmarks file.
        """
        for dir_ in os.listdir(self.media_dir):
            class_dir = os.path.join(self.media_dir, dir_)

            if not os.path.isdir(class_dir) or not dir_.isdigit():
                continue
            
            label_int: int = int(dir_)  # Use integer representation for labels

            for img_path in os.listdir(class_dir):
                img = cv2.imread(os.path.join(class_dir, img_path))
                if img is None:
                    continue
                img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

                results = self.hands.process(img_rgb)

                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        data_aux: list[float] = []
                        x_: list[float] = []
                        y_: list[float] = []

                        for lm in hand_landmarks.landmark:
                            x_.append(lm.x)
                            y_.append(lm.y)

                        min_x, min_y = min(x_), min(y_)
                        for lm in hand_landmarks.landmark:
                            data_aux.extend([lm.x - min_x, lm.y - min_y])

                        self.data.append(data_aux)
                        self.labels.append(label_int)

        self._save_and_cleanup()

    def extract_dyn_landmarks(self, requires_expression: bool, requires_bposition: bool) -> None:
        """
        Processes dynamic videos to extract hand, face (if requires_expression is True), 
        and pose landmarks, then saves the updated dataset to the landmarks file.
        """
        for dir_ in os.listdir(self.media_dir):
            class_dir = os.path.join(self.media_dir, dir_)

            if not os.path.isdir(class_dir) or not dir_.isdigit():
                continue

            label_int: int = int(dir_)  # Use integer representation for labels

            for video_path in os.listdir(class_dir):
                video_file = os.path.join(class_dir, video_path)
                cap = cv2.VideoCapture(video_file)

                if not cap.isOpened():
                    print(f"Error: Could not open video {video_file}.")
                    continue

                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret:
                        break

                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                    # Process landmarks
                    hand_results = self.dynamic_hands.process(frame_rgb)
                    face_results = self.face_mesh.process(frame_rgb) if requires_expression else None
                    pose_results = self.pose.process(frame_rgb) if requires_bposition else None

                    # Skip frame if no hand landmarks are found
                    if not hand_results.multi_hand_landmarks:
                        continue

                    for hand_landmarks in hand_results.multi_hand_landmarks:
                        data_aux: list[float] = []
                        self._extract_hand_landmarks(hand_landmarks, data_aux)

                        if pose_results and pose_results.pose_landmarks:
                            self._extract_pose_landmarks(pose_results, data_aux)
                            self._calculate_hand_body_position(hand_landmarks, pose_results, data_aux)

                        if requires_expression and face_results and face_results.multi_face_landmarks:
                            self._extract_face_landmarks(face_results, data_aux)
                            self._calculate_hand_face_position(hand_landmarks, face_results, data_aux)

                        self.data.append(data_aux)
                        self.labels.append(label_int)

                cap.release()

        self._save_and_cleanup()

    def _extract_hand_landmarks(self, hand_landmarks, data_aux: list[float]) -> None:
        x_: list[float] = []
        y_: list[float] = []
        z_: list[float] = []

        for lm in hand_landmarks.landmark:
            x_.append(lm.x)
            y_.append(lm.y)
            z_.append(lm.z)

        min_x, min_y, min_z = min(x_), min(y_), min(z_)
        for lm in hand_landmarks.landmark:
            data_aux.extend([lm.x - min_x, lm.y - min_y, lm.z - min_z])

    def _extract_face_landmarks(self, face_results, data_aux: list[float]) -> None:
        if face_results and face_results.multi_face_landmarks:
            for face_landmarks in face_results.multi_face_landmarks:
                for lm in face_landmarks.landmark:
                    data_aux.extend([lm.x, lm.y, lm.z])

    def _extract_pose_landmarks(self, pose_results, data_aux: list[float]) -> None:
        if pose_results and pose_results.pose_landmarks:
            for i, lm in enumerate(pose_results.pose_landmarks.landmark):
                if i not in {17, 18, 19, 20, 21, 22}:  # Exclude hand-related pose points
                    data_aux.extend([lm.x, lm.y, lm.z])

    def _calculate_hand_body_position(self, hand_landmarks, pose_results, data_aux: list[float]) -> None:
        """
        Calculates the position of the hands relative to the body landmarks.
        """
        if pose_results.pose_landmarks:
            for hand_point in hand_landmarks.landmark:
                hand_x, hand_y, hand_z = hand_point.x, hand_point.y, hand_point.z
                body_points = [pose_results.pose_landmarks.landmark[i] for i in range(33)]
                body_center_x = sum(point.x for point in body_points) / len(body_points)
                body_center_y = sum(point.y for point in body_points) / len(body_points)
                body_center_z = sum(point.z for point in body_points) / len(body_points)

                # Add relative hand position to data_aux
                data_aux.extend([hand_x - body_center_x, hand_y - body_center_y, hand_z - body_center_z])

    def _calculate_hand_face_position(self, hand_landmarks, face_results, data_aux: list[float]) -> None:
        """
        Calculates the position of the hands relative to the face landmarks.
        """
        if face_results and face_results.multi_face_landmarks:
            for hand_point in hand_landmarks.landmark:
                hand_x, hand_y, hand_z = hand_point.x, hand_point.y, hand_point.z
                face_points = face_results.multi_face_landmarks[0].landmark
                face_center_x = sum(point.x for point in face_points) / len(face_points)
                face_center_y = sum(point.y for point in face_points) / len(face_points)
                face_center_z = sum(point.z for point in face_points) / len(face_points)

                # Add relative hand position to data_aux
                data_aux.extend([hand_x - face_center_x, hand_y - face_center_y, hand_z - face_center_z])

    def _save_and_cleanup(self) -> None:
        """
        Saves the dataset to the pickle file and cleans up the media directory.
        """
        os.makedirs(os.path.dirname(self.landmarks_file_path), exist_ok=True)
        with open(self.landmarks_file_path, 'wb') as f:
            pickle.dump({'data': self.data, 'labels': self.labels}, f)
        print(f"Dataset updated and saved to {self.landmarks_file_path}")

        self.imer = CaptionManager() 
        self.imer.delete_media_dir(self.media_dir)
