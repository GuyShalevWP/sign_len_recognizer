import os
import cv2
import pickle
import mediapipe as mp

class DatasetCreator:
    def __init__(self, data_dir='./data', dataset_file='./datasets/data.pickle', label_dict_file='./label_dict/labels_dict.pickle'):
        """
        Initializes the DatasetCreator and loads the label-to-letter mapping.
        If no mapping exists, it creates a new one.

        :param data_dir: Directory where collected images are stored.
        :param dataset_file: Path to the dataset file.
        :param label_dict_file: File to store the label-to-letter mapping.
        """
        self.data_dir = data_dir
        self.dataset_file = dataset_file
        self.label_dict_file = label_dict_file
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)
        self.labels_dict = self.load_labels_dict()  # Load the label-to-letter mapping
        self.data, self.labels = self.load_existing_dataset()  # Load existing dataset, if any
        
        print(self.labels_dict)

    def load_labels_dict(self):
        """
        Load the label-to-letter dictionary from file, or initialize a new one if it doesn't exist.
        """
        if os.path.exists(self.label_dict_file):
            with open(self.label_dict_file, 'rb') as f:
                return pickle.load(f)
        else:
            return {}

    def save_labels_dict(self):
        """
        Save the label-to-letter dictionary to a file.
        """
        with open(self.label_dict_file, 'wb') as f:
            pickle.dump(self.labels_dict, f)

    def load_existing_dataset(self):
        """
        Load the existing dataset from the pickle file if it exists.
        Otherwise, return empty lists for data and labels.
        """
        if os.path.exists(self.dataset_file):
            with open(self.dataset_file, 'rb') as f:
                dataset = pickle.load(f)
                return dataset['data'], dataset['labels']
        else:
            return [], []

    def create_dataset(self):
        """
        Processes images from the data directory to extract hand landmarks and creates a dataset.
        Appends to the existing dataset if it exists.
        """
        # Loop through each numeric directory in the data directory
        for dir_ in os.listdir(self.data_dir):
            class_dir = os.path.join(self.data_dir, dir_)

            # Ensure the item is a directory and the name is numeric (skip files like .gitignore)
            if not os.path.isdir(class_dir) or not dir_.isdigit():
                continue

            label_int = int(dir_)

            # Process each image in the class folder
            for img_path in os.listdir(class_dir):
                img = cv2.imread(os.path.join(class_dir, img_path))  # Load image
                img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # Convert to RGB

                results = self.hands.process(img_rgb)  # Detect hand landmarks

                # If landmarks are detected, process them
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
                        for lm in hand_landmarks.landmark:
                            data_aux.append(lm.x - min(x_))
                            data_aux.append(lm.y - min(y_))

                        self.data.append(data_aux)
                        self.labels.append(label_int)  # Store class label as an integer

        # Save the updated dataset
        with open(self.dataset_file, 'wb') as f:
            pickle.dump({'data': self.data, 'labels': self.labels}, f)
        print(f"Dataset updated with new data and saved to {self.dataset_file}")
