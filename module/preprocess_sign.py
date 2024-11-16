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
        self.media_dir = './data/media'
        self.landmarks_file_path = landmarks_file_path
        
        # Initialize MediaPipe solutions
        self.mp_hands = mp.solutions.hands
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_pose = mp.solutions.pose

        self.hands = self.mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)
        self.face_mesh = self.mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, min_detection_confidence=0.5)
        self.pose = self.mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5)

        self.data, self.labels = self.load_existing_dataset()

    def load_existing_dataset(self):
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
            
            label_int = int(dir_)  # Use integer representation for labels

            for img_path in os.listdir(class_dir):
                img = cv2.imread(os.path.join(class_dir, img_path))
                if img is None:
                    continue
                img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

                results = self.hands.process(img_rgb)

                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        data_aux = []
                        x_, y_ = [], []

                        for lm in hand_landmarks.landmark:
                            x_.append(lm.x)
                            y_.append(lm.y)

                        min_x, min_y = min(x_), min(y_)
                        for lm in hand_landmarks.landmark:
                            data_aux.append(lm.x - min_x)
                            data_aux.append(lm.y - min_y)

                        self.data.append(data_aux)
                        self.labels.append(label_int)

        self._save_and_cleanup()

    def extract_dyn_landmarks(self) -> None:
        """
        Processes dynamic videos to extract hand, face, and pose landmarks, 
        and saves the updated dataset to the landmarks file.
        """
        for dir_ in os.listdir(self.media_dir):
            class_dir = os.path.join(self.media_dir, dir_)

            if not os.path.isdir(class_dir) or not dir_.isdigit():
                continue
            
            label_int = int(dir_)  # Use integer representation for labels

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

                    # Process with MediaPipe solutions
                    hand_results = self.hands.process(frame_rgb)
                    face_results = self.face_mesh.process(frame_rgb)
                    pose_results = self.pose.process(frame_rgb)

                    if hand_results.multi_hand_landmarks:
                        for hand_landmarks in hand_results.multi_hand_landmarks:
                            data_aux = []
                            x_, y_, z_ = [], [], []

                            # Extract hand landmarks
                            for lm in hand_landmarks.landmark:
                                x_.append(lm.x)
                                y_.append(lm.y)
                                z_.append(lm.z)

                            min_x, min_y, min_z = min(x_), min(y_), min(z_)
                            for lm in hand_landmarks.landmark:
                                data_aux.append(lm.x - min_x)
                                data_aux.append(lm.y - min_y)
                                data_aux.append(lm.z - min_z)

                            # Extract face landmarks (optional)
                            if face_results.multi_face_landmarks:
                                for face_landmarks in face_results.multi_face_landmarks:
                                    for lm in face_landmarks.landmark:
                                        data_aux.append(lm.x)
                                        data_aux.append(lm.y)
                                        data_aux.append(lm.z)

                            # Extract pose landmarks (optional)
                            if pose_results.pose_landmarks:
                                for lm in pose_results.pose_landmarks.landmark:
                                    data_aux.append(lm.x)
                                    data_aux.append(lm.y)
                                    data_aux.append(lm.z)

                            self.data.append(data_aux)
                            self.labels.append(label_int)

                cap.release()

        self._save_and_cleanup()

    def _save_and_cleanup(self):
        """
        Saves the dataset to the pickle file and cleans up the media directory.
        """
        os.makedirs(os.path.dirname(self.landmarks_file_path), exist_ok=True)
        with open(self.landmarks_file_path, 'wb') as f:
            pickle.dump({'data': self.data, 'labels': self.labels}, f)
        print(f"Dataset updated and saved to {self.landmarks_file_path}")

        self.imer = CaptionManager() 
        self.imer.delete_media_dir(self.media_dir)
