import cv2
import mediapipe as mp
import numpy as np
import tensorflow as tf
from config.config_utils import ConfigManager, Config
from utils.caption_utils import CaptionManager
from utils.vision_utils import VisionUtils


def initialize_translator(config_file_path: str):
    """
    Load the model and configuration data.
    """
    config: Config = ConfigManager(config_file_path).load_config()
    actions = np.array(list(config.sign_dict.values()))
    model = tf.keras.models.load_model(config.model_file_path)
    return config, actions, model


def process_frame(frame, holistic, config, sequence, sentence, predictions):
    """
    Process a single frame to detect keypoints, make predictions, and update the sentence.
    """
    vision = VisionUtils()
    caption_manager = CaptionManager()
    config, actions, model = config
    # Mediapipe detection
    image, results = vision.mediapipe_detection(frame, holistic)
    vision.draw_styled_landmarks(image, results)

    # Extract keypoints
    keypoints = vision.extract_keypoints(results)
    sequence.append(keypoints)
    sequence = sequence[-30:]

    # Predict if sequence is ready
    if len(sequence) == 30:
        res = model.predict(np.expand_dims(sequence, axis=0))[0]
        predictions.append(np.argmax(res))
        predict(res ,predictions, actions, sentence)

        # Add subtitle
        image = caption_manager.add_subtitle(frame, ' '.join(sentence))

    return image, sequence, sentence, predictions

def predict(res ,predictions, actions, sentence):
    threshold = 0.8
    # Check if the most frequent recent prediction matches the current one
    if np.unique(predictions[-10:])[0] == np.argmax(res):
        confidence = res[np.argmax(res)]  # Get confidence for the predicted action
        if confidence >= threshold:
            predicted_action = actions[np.argmax(res)]
            print(f"predicted_action: {predicted_action}")
            # Avoid appending duplicate consecutive actions
            if len(sentence) > 0: 
                if predicted_action != sentence[-1]:
                    sentence.append(predicted_action)
            else:
                sentence.append(predicted_action)
            return predicted_action  # Return the predicted action
    return None

def run_real_time_recognition(config_file_path: str):
    """
    Main function to run real-time sign language recognition.
    """
    config = initialize_translator(config_file_path)
    mp_holistic = mp.solutions.holistic

    # Initialize variables
    sequence, sentence, predictions = [], [], []
    
    # Open webcam
    cap = cv2.VideoCapture(0)
    with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
        try:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                # Process the frame
                frame, sequence, sentence, predictions = process_frame(
                    frame,  holistic, config, sequence, sentence, predictions
                )

                # Show frame
                cv2.imshow('OpenCV Feed', frame)

                # Exit on 'q'
                if cv2.waitKey(10) & 0xFF == ord('q'):
                    break
        finally:
            cap.release()
            cv2.destroyAllWindows()
