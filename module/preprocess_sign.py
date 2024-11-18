"""
Takes media (images/videos) from the data folder and converts them to a dataset.
"""
import os
import h5py
import cv2
import mediapipe as mp
import numpy as np

from utils.caption_utils import CaptionManager


class PreprocessSign:
    def __init__(self, landmarks_file_path: str) -> None:
        """
        Initializes the PreprocessSign class with the directory of media and the path to save the landmarks.

        :param landmarks_file_path: Path to the pickle file for saving processed landmarks and labels.
        """
        self.media_dir: str = './data/media'
        self.landmarks_file_path: str = landmarks_file_path
        self.imer = CaptionManager()

        # Initialize MediaPipe solutions
        self.mp_hands = mp.solutions.hands
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_pose = mp.solutions.pose

        self.hands = self.mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)
        self.dynamic_hands = self.mp_hands.Hands(static_image_mode=False, min_detection_confidence=0.3)
        self.face_mesh = self.mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, min_detection_confidence=0.5)
        self.pose = self.mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5)

        self._initialize_dataset()

    def _initialize_dataset(self) -> None:
        """
        Ensures the HDF5 file and datasets are initialized.
        """
        total_features = 1566
        if not os.path.exists(self.landmarks_file_path):
            with h5py.File(self.landmarks_file_path, 'w') as h5f:
                h5f.create_dataset('data', shape=(0, 20, total_features), maxshape=(None, 20, total_features))  # For dynamic data
                h5f.create_dataset('labels', shape=(0,), maxshape=(None,))
        print(f"Dataset initialized at {self.landmarks_file_path}")


    def _append_to_dataset(self, new_data: np.ndarray, new_labels: np.ndarray) -> None:
        """
        Appends new data and labels to the HDF5 file.

        :param new_data: Processed landmark data to append.
        :param new_labels: Corresponding labels to append.
        """
        with h5py.File(self.landmarks_file_path, 'a') as h5f:
            h5f['data'].resize((h5f['data'].shape[0] + new_data.shape[0]), axis=0)
            h5f['data'][-new_data.shape[0]:] = new_data
            h5f['labels'].resize((h5f['labels'].shape[0] + new_labels.shape[0]), axis=0)
            h5f['labels'][-new_labels.shape[0]:] = new_labels
        print(f"Appended {new_data.shape[0]} samples to the dataset.")

    # extract landmarks from static images
    def extract_st_landmarks(self) -> None:
        """
        Processes static images to extract hand landmarks and appends them directly to the dataset.
        """
        new_data = []
        new_labels = []
        total_features = 1566  # Fixed feature size for all samples

        for dir_ in os.listdir(self.media_dir):
            class_dir = os.path.join(self.media_dir, dir_)
            if not os.path.isdir(class_dir) or not dir_.isdigit():
                continue

            label_int: int = int(dir_)

            for img_path in os.listdir(class_dir):
                img = cv2.imread(os.path.join(class_dir, img_path))
                if img is None:
                    continue
                img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

                results = self.hands.process(img_rgb)
                if not results.multi_hand_landmarks:
                    continue

                for hand_landmarks in results.multi_hand_landmarks:
                    data_aux = []
                    x_, y_ = [], []

                    for lm in hand_landmarks.landmark:
                        x_.append(lm.x)
                        y_.append(lm.y)

                    min_x, min_y = min(x_), min(y_)
                    for lm in hand_landmarks.landmark:
                        # Add x, y, and a dummy z (0)
                        data_aux.extend([lm.x - min_x, lm.y - min_y, 0.0])  # Add z=0 for static data

                    # Pad the extracted features
                    padded_features = self._pad_features(data_aux, total_features)

                    new_data.append([padded_features])
                    new_labels.append(label_int)

                    print(new_data)

        # Append to the dataset
        self._append_to_dataset(np.array(new_data), np.array(new_labels))
        self.imer.delete_media_dir(self.media_dir)

    # extract landmarks from videos
    def extract_dyn_landmarks(self, requires_expression: bool = False, requires_bposition: bool = False) -> None:
        """
        Processes dynamic videos to extract landmarks and appends them directly to the dataset.
        """
        num_frames = 20
        new_data = []
        new_labels = []

        for dir_ in os.listdir(self.media_dir):
            class_dir = os.path.join(self.media_dir, dir_)
            if not os.path.isdir(class_dir) or not dir_.isdigit():
                continue

            label_int: int = int(dir_)

            for video_path in os.listdir(class_dir):
                video_file = os.path.join(class_dir, video_path)
                if not video_file.endswith('.mp4'):
                    continue

                sequence_data = self._extract_landmarks_from_video(
                    video_file, requires_expression, requires_bposition
                )

                if sequence_data is not None:
                    sequence_data = self._sample_frames(sequence_data, num_frames)
                    new_data.append(sequence_data)
                    new_labels.append(label_int)

        # Append to the dataset
        print(f"TEST new_data: {new_data}")
        self._append_to_dataset(np.array(new_data), np.array(new_labels))
        self.imer.delete_media_dir(self.media_dir)

    def _extract_landmarks_from_video(self, video_file, requires_expression, requires_bposition):
        cap = cv2.VideoCapture(video_file)
        if not cap.isOpened():
            print(f"Error: Could not open video {video_file}")
            return None

        sequence_data = []
        total_features = 1566  # Fixed feature size for all samples

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_landmarks = []

            # Process hands
            results = self.dynamic_hands.process(frame_rgb)
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    for lm in hand_landmarks.landmark:
                        frame_landmarks.extend([lm.x, lm.y, lm.z])

            # Process face (if required)
            if requires_expression:
                results_face = self.face_mesh.process(frame_rgb)
                if results_face.multi_face_landmarks:
                    for face_landmarks in results_face.multi_face_landmarks:
                        for lm in face_landmarks.landmark:
                            frame_landmarks.extend([lm.x, lm.y, lm.z])

            # Process pose (if required)
            if requires_bposition:
                results_pose = self.pose.process(frame_rgb)
                if results_pose.pose_landmarks:
                    for lm in results_pose.pose_landmarks.landmark:
                        frame_landmarks.extend([lm.x, lm.y, lm.z])

            # Normalize the extracted features
            normalized_landmarks = self._normalize_landmarks(frame_landmarks)

            # Pad the extracted features
            frame_landmarks = self._pad_features(normalized_landmarks, total_features)

            sequence_data.append(frame_landmarks)

            print(f"TEST sequence_data: {sequence_data}")

        cap.release()

        return np.array(sequence_data) if sequence_data else None

    def _sample_frames(self, sequence_data, num_frames):
        total_frames = len(sequence_data)
        indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)
        return np.array([sequence_data[i] for i in indices])

    def _normalize_landmarks(self, landmarks):
        landmarks = np.array(landmarks)
        mean = np.mean(landmarks)
        std = np.std(landmarks)
        return (landmarks - mean) / (std + 1e-6)

    def _pad_features(self, extracted_features: list[float], total_features: int = 1566) -> np.ndarray:
        """
        Pads the extracted features to ensure the correct total number of features.

        :param extracted_features: The list of extracted features (e.g., hand, face, pose).
        :param total_features: The total number of features required (default is 1566).
        :return: A padded numpy array of length `total_features`.
        """
        padded_features = np.zeros(total_features, dtype=np.float32)
        padded_features[:len(extracted_features)] = extracted_features
        return padded_features
