import time
import cv2
import mediapipe as mp
import numpy as np
import tensorflow as tf
from config.config_utils import ConfigManager, Config
from utils.caption_utils import CaptionManager
from utils.history_log_utils import conversation_log, save_log
from utils.vision_utils import VisionUtils


def initialize_translator(config_file_path: str):
    """
    Load the model and configuration data.
    """
    config: Config = ConfigManager(config_file_path).load_config()
    actions = np.array(list(config.sign_dict.values()))
    model = tf.keras.models.load_model(config.model_file_path)
    return config, actions, model


# def process_frame(frame, holistic, config, sequence, sentence, predictions):
#     """
#     Process a single frame to detect keypoints, make predictions, and update the sentence.
#     """
#     vision = VisionUtils()
#     caption_manager = CaptionManager()
#     config, actions, model = config
    
#     # Mediapipe detection
#     results = vision.mediapipe_detection(frame, holistic)

#     # Extract keypoints
#     keypoints = vision.extract_keypoints(results)
#     sequence.append(keypoints)
#     sequence = sequence[-30:]
#     # Predict if sequence is ready
#     if len(sequence) == 30:
#         res = model.predict(np.expand_dims(sequence, axis=0))[0]
#         predictions.append(np.argmax(res))
        
#         predict(res ,predictions, actions, sentence)

#         # Add subtitle
#         frame = caption_manager.add_subtitle(frame, ' '.join(sentence))

#     return frame, sequence, sentence, predictions

def process_frame(frame, holistic, config, sequence, letters, sentence, predictions, log_entries,start_time, time_freeze, current_time):
    """
    Process a single frame to detect keypoints, make predictions, and update the sentence.
    """
    vision = VisionUtils()
    caption_manager = CaptionManager()
    config, actions, model = config

    # Mediapipe detection
    results = vision.mediapipe_detection(frame, holistic)

    # Extract keypoints
    keypoints = vision.extract_keypoints(results)

    # Append to sequence and maintain sliding window
    sequence.append(keypoints)
    sequence = sequence[-30:]  # Keep the last 30 frames

    # Predict once we have at least 15 frames
    if len(sequence) >= 15:
        res = model.predict(np.expand_dims(sequence, axis=0), verbose=0)[0]
        predictions.append(np.argmax(res))

        # Process predictions and update the sentence
        prediction_res = predict(res, predictions, actions, sentence)

        # Update the last prediction time if a new sign is added
        if prediction_res:
            time_freeze = current_time

        # Add subtitles to the frame
        frame = caption_manager.add_subtitle(frame, ' '.join(sentence))

    if current_time - time_freeze > 4 and len(sentence) > 0:
        log_entry = ' '.join(sentence)
        log_entries = conversation_log(log_entry, start_time=start_time, log_entries=log_entries)
        sentence.clear()

    return frame, log_entries, time_freeze




# def predict(res ,predictions, actions, sentence):
#     threshold = 0.8
#     # Check if the most frequent recent prediction matches the current one
#     if np.unique(predictions[-10:])[0] == np.argmax(res):
#         confidence = res[np.argmax(res)]  # Get confidence for the predicted action
#         if confidence >= threshold:
#             predicted_action = actions[np.argmax(res)]
#             print(f"predicted_action: {predicted_action}")
#             # Avoid appending duplicate consecutive actions
#             if len(sentence) > 0: 
#                 if predicted_action != sentence[-1]:
#                     sentence.append(predicted_action)
#             else:
#                 sentence.append(predicted_action)
#             return predicted_action  # Return the predicted action
#     return None


    # if len(prediction_res) == 1:
    #     letters.append(prediction_res)
    # else:
    #     if letters:
    #         joined_letters = ''.join(letters)
    #         sentence.append(joined_letters)  # Add joined letters as a word
    #     sentence.append(prediction_res)
    # if current_time - time_freeze > 2 and len(letters) > 0:
    #     letters.clear()

def predict(res, predictions, actions, sentence):
    """
    Process the model's output to update the sentence.
    """
    threshold = 0.6
    high_confidence_threshold = 0.8

    # High-confidence immediate recognition
    if np.max(res) > high_confidence_threshold:
        predicted_action = actions[np.argmax(res)]
        print(f"High confidence action detected: {predicted_action}")
        if len(sentence) == 0 or predicted_action != sentence[-1]:
            sentence.append(predicted_action)
        return predicted_action

    # Fallback to consistency-based prediction
    if len(predictions) > 10 and np.unique(predictions[-10:])[0] == np.argmax(res):
        confidence = res[np.argmax(res)]
        if confidence >= threshold:
            predicted_action = actions[np.argmax(res)]
            print(f"Predicted action: {predicted_action}")
            if len(sentence) == 0 or predicted_action != sentence[-1]:
                sentence.append(predicted_action)
            return predicted_action

    return None



def run_real_time_recognition(config_file_path: str):
    """
    Main function to run real-time sign language recognition.
    """
    config = initialize_translator(config_file_path)
    mp_holistic = mp.solutions.holistic

    # Initialize variables
    sequence, letters, sentence, predictions = [], [], [], []
    log_entries = []
    start_time = time.time()
    time_freeze = time.time()

    # Open webcam
    cap = cv2.VideoCapture(0)
    with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
        try:
            while cap.isOpened():
                ret, frame = cap.read()
                current_time = time.time()
                if not ret:
                    break

                # Process the frame
                frame ,log_entries, time_freeze = process_frame(
                    frame=frame,  
                    holistic=holistic, 
                    config=config, 
                    letters=letters, 
                    sequence=sequence, 
                    sentence=sentence, 
                    predictions=predictions, 
                    log_entries=log_entries,
                    start_time=start_time, 
                    time_freeze=time_freeze, 
                    current_time=current_time
                )


                # Show frame
                cv2.imshow('OpenCV Feed', frame)

                # Exit on 'q'
                if cv2.waitKey(10) & 0xFF == ord('q'):
                    break
        finally:
            save_log(log_entries)
            cap.release()
            cv2.destroyAllWindows()
