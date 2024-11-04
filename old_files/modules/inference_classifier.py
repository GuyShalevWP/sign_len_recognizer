from utils.camera.camera_utils import find_working_camera
import pickle
import cv2
import mediapipe as mp
import numpy as np

import warnings
warnings.filterwarnings("ignore")

class GestureRecognizer:
    def __init__(self, model_file='./models/model.p', data_file='./datasets/data.pickle', label_dict_file='./label_dict/labels_dict.pickle'):
        """
        Initializes the GestureRecognizer with the trained model, dataset, and label dictionary.

        :param model_file: Path to the trained model file.
        :param data_file: Path to the dataset file.
        :param label_dict_file: Path to the label dictionary file.
        """
        # Load the trained model
        self.model = pickle.load(open(model_file, 'rb'))['model']
        # Load the dataset
        self.dataset = pickle.load(open(data_file, 'rb'))
        # Start webcam feed
        self.cap = find_working_camera()

        if not self.cap:
            print("Couldn't find any camera. Check if the camera is connected.")
            return

        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)
        # Load the label dictionary
        self.labels_dict = self.load_labels_dict(label_dict_file)

    def load_labels_dict(self, label_dict_file):
        """
        Load the label dictionary from file.

        :param label_dict_file: Path to the label dictionary file.
        :return: A dictionary mapping numeric labels to letters.
        """
        with open(label_dict_file, 'rb') as f:
            return pickle.load(f)

    def is_similar(self, current_hand_data, predicted_character, tolerance=0.2):
        """
        Compares the current hand landmarks to the stored data for the predicted class to ensure similarity.

        :param current_hand_data: The hand landmarks detected in the current frame.
        :param predicted_character: The character predicted by the model.
        :param tolerance: Tolerance value to accept or reject the match.
        :return: True if the hand landmarks are similar to the stored data, False otherwise.
        """
        predicted_label = [k for k, v in self.labels_dict.items() if v == predicted_character][0]
        matching_data = [self.dataset['data'][i] for i, label in enumerate(self.dataset['labels']) if label == predicted_label]

        if not matching_data:
            return False

        # Check if the current hand landmarks match any of the stored landmarks within the tolerance
        for stored_hand_data in matching_data:
            dist = np.linalg.norm(np.array(current_hand_data) - np.array(stored_hand_data))
            if dist < tolerance:
                return True
        return False

    def get_frame(self):
        """
        Captures video from the webcam, processes it with MediaPipe, and returns a frame suitable for display.
        This is used to update the QLabel in the PyQt6 window.
        """
        ret, frame = self.cap.read()
        if not ret:
            return None

        # Process the frame with MediaPipe for hand landmarks
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)

        # If hand landmarks are detected
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                hand_data_aux = []
                x_hand = []
                y_hand = []

                # Extract x and y coordinates of each landmark
                for lm in hand_landmarks.landmark:
                    x_hand.append(lm.x)
                    y_hand.append(lm.y)

                # Normalize the coordinates
                for lm in hand_landmarks.landmark:
                    hand_data_aux.append(lm.x - min(x_hand))
                    hand_data_aux.append(lm.y - min(y_hand))

                # Ensure correct landmark count
                if len(hand_data_aux) == 42:
                    prediction = self.model.predict([np.asarray(hand_data_aux)])
                    predicted_character = self.labels_dict[int(prediction[0])]

                    # Verify that the current gesture matches the stored gestures
                    if self.is_similar(hand_data_aux, predicted_character):
                        cv2.putText(frame, predicted_character, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 255, 0), 3)

        return frame

    def release_camera(self):
        """
        Releases the webcam resource when recognition is stopped.
        """
        if self.cap and self.cap.isOpened():
            self.cap.release()
