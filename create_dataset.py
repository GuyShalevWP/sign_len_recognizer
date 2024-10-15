import os
import cv2
import pickle
import mediapipe as mp

class DatasetCreator:
    def __init__(self, data_dir='./data'):
        """
        Initializes the DatasetCreator with a data directory and sets up the MediaPipe hand detector.

        :param data_dir: Directory where collected images are stored.
        """
        self.data_dir = data_dir
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)

    def create_dataset(self):
        """
        Processes images from the data directory to extract hand landmarks and creates a dataset.
        Saves the dataset as a pickle file.
        """
        data = []
        labels = []

        # Loop through each class folder in the data directory
        for dir_ in os.listdir(self.data_dir):
            class_dir = os.path.join(self.data_dir, dir_)
            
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

                        data.append(data_aux)
                        labels.append(dir_)  # Store class label

        # Save the processed data and labels as a pickle file
        with open('data.pickle', 'wb') as f:
            pickle.dump({'data': data, 'labels': labels}, f)
