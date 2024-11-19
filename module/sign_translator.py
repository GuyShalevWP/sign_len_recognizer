import time
import cv2
import mediapipe as mp
import numpy as np
import tensorflow as tf
from dataclasses import dataclass, field

from config.config_utils import ConfigManager, Config
from utils.history_log_utils import log_sign, save_log

@dataclass
class TranslatorConfig:
    """
    Configuration data required for the translator, including the trained model, 
    labels dictionary for decoding predictions, and MediaPipe Hands instance.
    """
    model: tf.keras.Model
    labels_dict: dict[int, str]
    hands: mp.solutions.hands.Hands

@dataclass
class TranslatorState:
    """
    Tracks the runtime state of the translator, including start time, list of log entries, 
    and the last logged sign to prevent duplicate entries.
    """
    start_time: float = field(default_factory=time.time)
    log_entries: list[str] = field(default_factory=list)
    last_logged_sign: str = None

# Initialize the translator with model, labels, and logging setup
def initialize_translator(config_file_path: str) -> TranslatorConfig:
    """
    Initializes and returns the TranslatorConfig with model and settings loaded from 
    a configuration file.
    
    :param config_file_path: Path to the JSON configuration file.
    :return: Initialized TranslatorConfig object.
    """
    config: Config = ConfigManager(config_file_path).load_config()
    model = tf.keras.models.load_model(config.model_file_path)
    preprocessed_labels = {k: v["val"] for k, v in config.sign_dict.items()}
    hands = mp.solutions.hands.Hands(static_image_mode=True, min_detection_confidence=0.3)
    
    return TranslatorConfig(model, preprocessed_labels, hands)

def process_frame(frame: np.ndarray, config: TranslatorConfig, state: TranslatorState) -> np.ndarray:
    """
    Processes a video frame to detect hand landmarks, predicts the sign language 
    character, and updates log entries if the character changes.

    :param frame: Current video frame to process.
    :param config: Configuration data, including model and label dictionary.
    :param state: Runtime state, including log entries and last recognized sign.
    :return: Frame with subtitles added for the recognized sign.
    """
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = config.hands.process(frame_rgb)
    subtitle_text = ""

    # Check for detected hand landmarks and process each hand
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            data_aux = []
            x_, y_, z_ = [], [], []

            # Collect x, y, z coordinates
            for lm in hand_landmarks.landmark:
                x_.append(lm.x)
                y_.append(lm.y)
                z_.append(lm.z)

            # Normalize the coordinates
            min_x, min_y, min_z = min(x_), min(y_), min(z_)
            for lm in hand_landmarks.landmark:
                data_aux.extend([
                    lm.x - min_x,  # Normalize x
                    lm.y - min_y,  # Normalize y
                    lm.z - min_z   # Normalize z
                ])

            # Pad `data_aux` to 1566 features
            total_features = 1566
            padded_data_aux = np.zeros(total_features, dtype=np.float32)
            padded_data_aux[:len(data_aux)] = data_aux

            # Create a sequence of 20 identical frames
            sequence_data = np.tile(padded_data_aux, (20, 1)).reshape(1, 20, total_features)

            # Predict the character and log it if it’s different from the last one
            predicted_character = predict(sequence_data, config)
            if predicted_character:
                subtitle_text = predicted_character
                state.last_logged_sign = log_sign(
                    sign_text=subtitle_text, 
                    last_logged_sign=state.last_logged_sign, 
                    start_time=state.start_time, 
                    log_entries=state.log_entries
                )
    # Add subtitle if there is a recognized character
    if subtitle_text:
        frame = add_subtitle(frame, subtitle_text)
    return frame

# Add subtitle to the frame with recognized sign
def add_subtitle(frame: np.ndarray, text: str) -> np.ndarray:
    """
    Adds a subtitle with the recognized sign text at the bottom of the frame.

    :param frame: Video frame where subtitle will be added.
    :param text: Text to display as the subtitle.
    :return: Frame with subtitle overlay.
    """
    H, W, _ = frame.shape
    subtitle_height = 50
    overlay = frame.copy()
    text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)[0]
    text_x = (W - text_size[0]) // 2
    subtitle_x1 = text_x - 10
    subtitle_x2 = text_x + text_size[0] + 10
    subtitle_y1 = H - subtitle_height
    subtitle_y2 = H

    # Draw a semi-transparent black rectangle for subtitle background
    cv2.rectangle(overlay, (subtitle_x1, subtitle_y1), (subtitle_x2, subtitle_y2), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
    cv2.putText(frame, text, (text_x, H - 15), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
    return frame

# Make a prediction based on normalized landmark data
def predict(sequence_data: np.ndarray, config: TranslatorConfig) -> str | None:
    """
    Predicts the sign language character based on a sequence of normalized landmark data.

    :param sequence_data: A sequence of frames, each with normalized landmarks.
    :param config: TranslatorConfig containing the model and preprocessed labels dictionary.
    :return: Predicted character if confidence is above threshold, else None.
    """
    tolerance = 0.6
    prediction = config.model.predict(sequence_data, verbose=0)  # Disable verbose for speed
    predicted_index = np.argmax(prediction)
    confidence = prediction[0][predicted_index]

    # Direct access to preprocessed labels
    return config.labels_dict.get(predicted_index, "") if confidence >= tolerance else None

# Start the real-time sign translation
def start_translation(config_file_path: str) -> None:
    """
    Begins the sign language translation process, showing real-time predictions on the video feed
    and logging recognized signs.

    :param config_file_path: Path to configuration file with model and label data.
    """
    config = initialize_translator(config_file_path)
    state = TranslatorState()
    cap = cv2.VideoCapture(0)

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error: Could not capture image from webcam.")
                break

            # Process frame for sign recognition and display it
            frame = process_frame(frame, config, state)
            cv2.imshow('Sign Language Recognition', frame)

            # Exit loop if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    except KeyboardInterrupt:
        # Handle interrupt to ensure log is saved
        print("\nApplication interrupted by user.")
    finally:
        # Save log to file on exit and release resources
        save_log(state.log_entries)
        cap.release()
        cv2.destroyAllWindows()
