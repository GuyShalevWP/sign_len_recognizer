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
    reference_coords_dict: dict[int, np.ndarray]  # Dictionary for pre-saved reference coordinates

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
    
    # Preload reference coordinates (example; replace with actual data loading)
    reference_coords_dict = preload_reference_coordinates(model, preprocessed_labels)
    
    return TranslatorConfig(model, preprocessed_labels, hands, reference_coords_dict)

def extract_reference_patterns(model: tf.keras.Model, labels_dict: dict[int, str]) -> dict[int, np.ndarray]:
    """
    Extract reference landmark patterns for each gesture from the trained model.

    :param model: Trained TensorFlow/Keras model.
    :param labels_dict: Dictionary mapping class indices to gesture names.
    :return: Dictionary mapping each label index to its average landmark pattern.
    """
    reference_patterns = {}
    for label_index in labels_dict:
        # Generate synthetic data (or retrieve embeddings, if applicable)
        dummy_input = np.zeros((1, 20, 1566))  # Adjust dimensions as per your dataset
        prediction_layer_output = model.predict(dummy_input, verbose=0)
        reference_patterns[label_index] = prediction_layer_output[0]  # Store the reference pattern
    return reference_patterns

def compare_and_predict(sequence_data: np.ndarray, reference_patterns: dict[int, np.ndarray], labels_dict: dict[int, str], tolerance: float = 0.5) -> str | None:
    """
    Compare live sequence data with reference patterns to find the most similar label.

    :param sequence_data: Flattened live landmarks of shape (1566,).
    :param reference_patterns: Dictionary of label indices to reference patterns of shape (1566,).
    :param labels_dict: Dictionary of label indices to label names.
    :param tolerance: Threshold for similarity.
    :return: Predicted label if similarity is above tolerance, else None.
    """
    sequence_data = sequence_data.flatten()
    min_distance = float('inf')
    predicted_label = None

    for label, ref_pattern in reference_patterns.items():
        if sequence_data.shape != ref_pattern.shape:
            print(f"Skipping label {label}: shape mismatch (live={sequence_data.shape}, ref={ref_pattern.shape})")
            continue

        # Calculate similarity (e.g., Euclidean distance)
        similarity_score = np.linalg.norm(sequence_data - ref_pattern)
        if similarity_score < min_distance:
            min_distance = similarity_score
            predicted_label = label

    if min_distance < tolerance:
        return labels_dict.get(predicted_label, None)
    return None

def preload_reference_coordinates(model: tf.keras.Model, labels_dict: dict[int, str]) -> dict[int, np.ndarray]:
    """
    Loads or generates reference coordinates for gestures from the model or data.

    :param model: The trained model.
    :param labels_dict: Label dictionary mapping indices to gesture names.
    :return: Dictionary mapping label indices to reference coordinates.
    """
    total_features = 1566
    reference_coords = {}

    for label_index in labels_dict:
        # Simulate extracting a padded feature vector for each gesture
        dummy_data = np.zeros(total_features, dtype=np.float32)  # Example padded data
        dummy_sequence = np.tile(dummy_data, (20, 1)).reshape(1, 20, total_features)  # Shape (1, 20, 1566)
        
        prediction = model.predict(dummy_sequence, verbose=0)  # Use a single dummy sequence
        reference_coords[label_index] = np.mean(prediction, axis=0)  # Use prediction as reference

    return reference_coords

def process_frame(frame: np.ndarray, config: TranslatorConfig, state: TranslatorState, reference_patterns: dict[int, np.ndarray]) -> np.ndarray:
    """
    Process a video frame to detect landmarks, compare/predict the gesture, and update log entries.

    :param frame: Current video frame.
    :param config: TranslatorConfig containing the model and labels.
    :param state: TranslatorState to manage logs and last gesture.
    :param reference_patterns: Reference patterns for comparison.
    :return: Annotated video frame.
    """
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = config.hands.process(frame_rgb)
    subtitle_text = ""

    if results.multi_hand_landmarks:
        sequence_data = []
        for hand_landmarks in results.multi_hand_landmarks:
            data_aux = []
            x_, y_, z_ = [], [], []

            # Collect coordinates
            for lm in hand_landmarks.landmark:
                x_.append(lm.x)
                y_.append(lm.y)
                z_.append(lm.z)

            # Normalize and pad landmarks
            min_x, min_y, min_z = min(x_), min(y_), min(z_)
            for lm in hand_landmarks.landmark:
                data_aux.extend([lm.x - min_x, lm.y - min_y, lm.z - min_z])
            total_features = 1566
            padded_data_aux = np.zeros(total_features, dtype=np.float32)
            padded_data_aux[:len(data_aux)] = data_aux
            sequence_data.append(padded_data_aux)

        # Ensure the sequence has exactly 20 frames
        if len(sequence_data) < 20:
            # Repeat the last frame or pad with zeros
            while len(sequence_data) < 20:
                sequence_data.append(sequence_data[-1] if sequence_data else np.zeros(total_features, dtype=np.float32))

        # Convert to sequence of 20 frames
        sequence_data = np.array(sequence_data[-20:]).reshape(1, 20, total_features)

        # Compare and predict gesture
        subtitle_text = compare_and_predict(sequence_data[0], reference_patterns, config)

        # Log recognized gesture
        if subtitle_text:
            state.last_logged_sign = log_sign(
                sign_text=subtitle_text,
                last_logged_sign=state.last_logged_sign,
                start_time=state.start_time,
                log_entries=state.log_entries,
            )

    # Add subtitle if gesture is recognized
    if subtitle_text:
        frame = add_subtitle(frame, subtitle_text)
    return frame

def predict_by_similarity(live_landmarks: np.ndarray, reference_coords_dict: dict[int, np.ndarray], labels_dict: dict[int, str], tolerance: float) -> str | None:
    """
    Predicts the gesture based on similarity to reference coordinates.

    :param live_landmarks: Normalized landmarks from the live frame.
    :param reference_coords_dict: Dictionary of label indices to reference coordinates.
    :param labels_dict: Label dictionary mapping indices to gesture names.
    :param tolerance: Similarity threshold for a match.
    :return: Predicted label if a match is found; otherwise None.
    """
    for label_index, ref_coords in reference_coords_dict.items():
        if live_landmarks.shape != ref_coords.shape:
            print(f"Dimension mismatch: live={live_landmarks.shape}, ref={ref_coords.shape}")
            continue  # Skip mismatched entries

        similarity_score = np.linalg.norm(live_landmarks - ref_coords)  # Euclidean distance
        if similarity_score <= tolerance:
            return labels_dict.get(label_index, None)
    return None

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

    cv2.rectangle(overlay, (subtitle_x1, subtitle_y1), (subtitle_x2, subtitle_y2), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
    cv2.putText(frame, text, (text_x, H - 15), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
    return frame

def start_translation(config_file_path: str) -> None:
    """
    Start real-time sign translation with gesture comparison and prediction.

    :param config_file_path: Path to configuration file.
    """
    config = initialize_translator(config_file_path)
    state = TranslatorState()

    # Extract reference patterns from the model
    reference_patterns = extract_reference_patterns(config.model, config.labels_dict)

    cap = cv2.VideoCapture(0)
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error: Could not capture image from webcam.")
                break

            # Process frame for sign recognition
            frame = process_frame(frame, config, state, reference_patterns)
            cv2.imshow('Sign Language Recognition', frame)

            # Exit loop if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        save_log(state.log_entries)
        cap.release()
        cv2.destroyAllWindows()
