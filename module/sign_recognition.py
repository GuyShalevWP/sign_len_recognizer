import cv2
import mediapipe as mp
import numpy as np
import tensorflow as tf

from config.config_utils import ConfigManager, Config # Assuming this handles label decoding

class SignLanguageRecognizer:
    def __init__(self, config_file_path: str,  camera_index=0) -> None:
        """
        Initializes the SignLanguageRecognizer class for real-time hand sign recognition.
        
        :param config_file_path: Path to the configuration JSON file.
        :param camera_index: Index of the camera to use for capturing video.
        """
        # Load configuration data, which includes model path, labels, and other paths
        config: Config = ConfigManager(config_file_path).load_config()

        # Load the model using the path from the configuration file
        self.model = tf.keras.models.load_model(config.model_file_path)
        
        # Use labels directly from the Config object
        self.labels_dict = config.sign_dict

        self.cap = cv2.VideoCapture(camera_index)
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles

    def process_frame(self, frame):
        """
        Processes a single video frame to detect hand landmarks and make a prediction for each hand detected.

        :param frame: A single frame from the video capture.
        :return: Frame with predictions and bounding boxes drawn for each detected hand.
        """
        H, W, _ = frame.shape
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # Convert frame to RGB for MediaPipe

        # Process frame with MediaPipe Hands model to detect landmarks
        results = self.hands.process(frame_rgb)
        if results.multi_hand_landmarks:
            # Process each detected hand
            for hand_landmarks in results.multi_hand_landmarks:
                data_aux, x_, y_ = [], [], []

                # Draw hand landmarks on the frame for visualization
                self.mp_drawing.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style()
                )

                # Extract and normalize hand landmarks
                for lm in hand_landmarks.landmark:
                    x_.append(lm.x)
                    y_.append(lm.y)

                # Normalize landmark positions relative to the hand's bounding box
                for lm in hand_landmarks.landmark:
                    data_aux.append(lm.x - min(x_))
                    data_aux.append(lm.y - min(y_))

                # Define bounding box for the detected hand
                x1, y1 = int(min(x_) * W) - 10, int(min(y_) * H) - 10
                x2, y2 = int(max(x_) * W) + 10, int(max(y_) * H) + 10

                # Predict the sign language character for the current hand
                predicted_character = self.predict(data_aux)

                # Draw bounding box and predicted label for each hand
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 0), 4)
                cv2.putText(
                    frame, predicted_character, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 3, cv2.LINE_AA
                )
        return frame

    def predict(self, data_aux):
        """
        Predicts the sign language character based on hand landmarks.

        :param data_aux: List of processed landmarks data.
        :return: Predicted character if confidence is above threshold, else "Unknown".
        """
        tolerance = 0.9 # Minimum confidence threshold to consider prediction
        data_aux = np.array(data_aux).reshape(1, -1)
        prediction = self.model.predict(data_aux)
        predicted_index = np.argmax(prediction)
        confidence = prediction[0][predicted_index]

        # Only return the predicted character if confidence is above the tolerance
        if confidence >= tolerance:
            return self.labels_dict.get(predicted_index, "Unknown")
        else:
            return None  # or return None if you want no label displayed
        
    def start_recognition(self):
        """
        Starts the real-time sign language recognition loop.
        """
        while True:
            ret, frame = self.cap.read()  # Capture a frame from the webcam
            if not ret:
                print("Error: Could not capture image from webcam.")
                break

            # Process and display the frame
            frame = self.process_frame(frame)
            cv2.imshow('Sign Language Recognition', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break  # Exit loop if 'q' is pressed

        self.cap.release()
        cv2.destroyAllWindows()
