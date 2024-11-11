"""
Takes images from the data folder and converts them to a dataset
"""
import os
import pickle
import cv2
import mediapipe as mp

from utils.image_utils import ImageManager

class PreprocessSign:
    def __init__(self, landmarks_save_path: str) -> None:
        """
        Initializes the PreprocessSign class with the directory of images and the path to save the landmarks.

        :param labels_dir: Path to the JSON file containing label mappings and settings.
        """
        self.image_dir = './data/images'
        self.landmarks_save_path = landmarks_save_path
        
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)
        self.data, self.labels = self.load_existing_dataset()

    def load_existing_dataset(self):
        """
        Load the existing dataset from the pickle file if it exists.
        Otherwise, return empty lists for data and labels.
        """
        if os.path.exists(self.landmarks_save_path):
            with open(self.landmarks_save_path, 'rb') as f:
                dataset = pickle.load(f)
                return dataset['data'], dataset['labels']
        else:
            return [], []

    def extract_landmarks(self) -> None:
        """
        Processes each image to extract hand landmarks and label data using relative positioning,
        and saves the updated landmarks and labels immediately after processing.
        """

        # Process each label directory in the image directory
        for dir_ in os.listdir(self.image_dir):
            class_dir = os.path.join(self.image_dir, dir_)

            # Ensure the item is a directory and the name is numeric (skip files like .gitignore)
            if not os.path.isdir(class_dir) or not dir_.isdigit():
                continue
            
            label_int = int(dir_)  # Use integer representation for labels

            for img_path in os.listdir(class_dir):
                img = cv2.imread(os.path.join(class_dir, img_path))
                if img is None:
                    continue  # Skip if the image can't be read
                img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

                results = self.hands.process(img_rgb)

                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        data_aux = []
                        x_ = []
                        y_ = []

                        # Extract x and y coordinates of each landmark
                        for lm in hand_landmarks.landmark:
                            x_.append(lm.x)
                            y_.append(lm.y)

                        # Normalize the coordinates and store in data_aux
                        min_x, min_y = min(x_), min(y_)
                        for lm in hand_landmarks.landmark:
                            data_aux.append(lm.x - min_x)
                            data_aux.append(lm.y - min_y)

                        self.data.append(data_aux)
                        self.labels.append(label_int)

        # Save updated landmarks and labels directly within this method
        os.makedirs(os.path.dirname(self.landmarks_save_path), exist_ok=True)
        with open(self.landmarks_save_path, 'wb') as f:
            pickle.dump({'data': self.data, 'labels': self.labels}, f)
        print(f"Dataset updated with new data and saved to {self.landmarks_save_path}")

        # Clean up the image directory
        self.imer = ImageManager() 
        self.imer.delete_image_dir(self.image_dir)
