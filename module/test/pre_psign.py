"""
Takes media (images/videos) from the data folder and converts them to a dataset.
"""
import os
import h5py
import cv2
import mediapipe as mp

from utils.caption_utils import CaptionManager
from utils.sign_utils import SignUtils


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
        Load the existing dataset from the HDF5 file if it exists.
        Otherwise, return empty lists for data and labels.
        """
        if os.path.exists(self.landmarks_file_path):
            with h5py.File(self.landmarks_file_path, 'r') as f:
                data = f['data'][:]
                labels = f['labels'][:]
            return data.tolist(), labels.tolist()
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

        :param requires_expression: Whether facial expressions need to be processed.
        :param requires_bposition: Whether hand-body position relations need to be processed.
        """
        for dir_ in os.listdir(self.media_dir):
            class_dir = os.path.join(self.media_dir, dir_)

            if not os.path.isdir(class_dir) or not dir_.isdigit():
                continue

            label_int: int = int(dir_)

            for video_path in os.listdir(class_dir):
                video_file = os.path.join(class_dir, video_path)
                cap = cv2.VideoCapture(video_file)

                if not cap.isOpened():
                    print(f"Error: Could not open video {video_file}.")
                    continue

                prev_hand_landmarks = None
                prev_frame_time = None

                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret:
                        break

                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                    # Process landmarks
                    hand_results = self.dynamic_hands.process(frame_rgb)
                    face_results = self.face_mesh.process(frame_rgb) if requires_expression else None
                    pose_results = self.pose.process(frame_rgb) if requires_bposition else None

                    if not hand_results.multi_hand_landmarks:
                        continue

                    current_frame_time = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0  # Frame time in seconds
                    dt = (current_frame_time - prev_frame_time) if prev_frame_time else 0.0
                    prev_frame_time = current_frame_time

                    for hand_landmarks in hand_results.multi_hand_landmarks:
                        data_aux: list[float] = []

                        # Extract hand features
                        hand_features = SignUtils.extract_hand_features(hand_landmarks.landmark)
                        data_aux.extend(hand_features.values())

                        # Calculate movement and velocity
                        if prev_hand_landmarks:
                            movements = SignUtils.calculate_movement(hand_landmarks.landmark, prev_hand_landmarks)
                            velocities = SignUtils.calculate_velocity(hand_landmarks.landmark, prev_hand_landmarks, dt)
                            data_aux.extend(movements)
                            data_aux.extend(velocities)

                        # Extract relative positions
                        if pose_results and pose_results.pose_landmarks:
                            self._calculate_hand_body_position(hand_landmarks, pose_results, data_aux)

                        if requires_expression and face_results and face_results.multi_face_landmarks:
                            self._calculate_hand_face_position(hand_landmarks, face_results, data_aux)
                            face_features = SignUtils.calculate_facial_expression(face_results.multi_face_landmarks[0].landmark)
                            if face_features:
                                data_aux.extend(face_features.values())

                        self.data.append(data_aux)
                        self.labels.append(label_int)

                        prev_hand_landmarks = hand_landmarks.landmark

                        #test 
                        for idx, sequence in enumerate(self.data):
                            print(f"Data index {idx}: Length = {len(sequence)}")
                        #test 

                cap.release()

        self._save_and_cleanup()

    def _calculate_hand_body_position(self, hand_landmarks, pose_results, data_aux: list[float]) -> None:
        """
        Adds relative hand positions to data_aux using SignUtils.
        """
        if pose_results and pose_results.pose_landmarks:
            body_points = [pose_results.pose_landmarks.landmark[i] for i in range(33)]
            relative_positions = SignUtils.calculate_relative_position(hand_landmarks.landmark, body_points)
            data_aux.extend(relative_positions)

    def _calculate_hand_face_position(self, hand_landmarks, face_results, data_aux: list[float]) -> None:
        """
        Adds relative hand-to-face positions to data_aux using SignUtils.
        """
        if face_results and face_results.multi_face_landmarks:
            face_points = face_results.multi_face_landmarks[0].landmark
            relative_positions = SignUtils.calculate_relative_position(hand_landmarks.landmark, face_points)
            data_aux.extend(relative_positions)

    def _save_and_cleanup(self) -> None:
        """
        Saves the dataset to the HDF5 file and cleans up the media directory.
        """
        os.makedirs(os.path.dirname(self.landmarks_file_path), exist_ok=True)
        with h5py.File(self.landmarks_file_path, 'w') as f:
            f.create_dataset('data', data=self.data)
            f.create_dataset('labels', data=self.labels)
        print(f"Dataset updated and saved to {self.landmarks_file_path}")

        self.imer = CaptionManager()
        self.imer.delete_media_dir(self.media_dir)