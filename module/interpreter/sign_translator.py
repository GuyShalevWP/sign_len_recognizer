import time
import mediapipe as mp
import tensorflow as tf
import numpy as np

from utils.logging_utils import setup_logger
from utils.camera_utils import CameraHandler
from utils.history_log_utils import conversation_log, save_log
from utils.vision_utils import VisionUtils
from config.config_utils import ConfigManager, Config


class SignRecognition:
    def __init__(self, config_file_path: str, device_index: int = 0) -> None:
        """
        Initialize the sign recognition system.

        Parameters
        ----------
        config_file_path: Path to the configuration file containing model details and actions.
        device_index: Index of the camera to be used.
        """
        self.logger = setup_logger(name=__name__)
        self.logger.info("Initializing SignRecognition system.")

        try:
            self.camera = CameraHandler(device_index)  # CameraHandler for camera operations
        except RuntimeError as e:
            self.logger.critical(f"Camera initialization failed: {e}")
            raise

        try:
            self.actions, self.model = self.initialize_translator(config_file_path)
        except RuntimeError as e:
            self.logger.critical(f"Model or configuration initialization failed: {e}")
            raise

        self.log_entries: list[str] = []
        self.start_time: float = time.time()
        self.time_freeze: float = time.time()
        self.sequence: list[np.ndarray] = []
        self.sentence: list[str] = []
        self.predictions: list[int] = []

        self.holistic = mp.solutions.holistic.Holistic(
            min_detection_confidence=0.5, min_tracking_confidence=0.5
        )
        
        # Initialize VisionUtils once
        self.vision_utils = VisionUtils()

    def initialize_translator(self, config_file_path: str) -> tuple[np.ndarray, tf.keras.Model]:
        """
        Load the model and configuration data.

        Parameters
        ----------
        config_file_path: Path to the configuration file to load actions and model details.

        Returns
        ----------
        A tuple containing the list of actions and the loaded TensorFlow model.
        """
        config: Config = ConfigManager(config_file_path).load_config()
        actions = np.array(list(config.sign_dict.values()))
        
        self.logger.info("Loading TensorFlow model.")
        try:
            model = tf.keras.models.load_model(config.model_file_path)
        except Exception as e:
            error_message = f"Failed to load TensorFlow model: {e}"
            self.logger.error(error_message)
            raise RuntimeError(error_message)
        
        self.logger.info("Model and actions loaded successfully.")
        return actions, model

    def process_next_frame(self) -> tuple[np.ndarray | None, str]:
        """
        Process the next frame from the video feed.

        Returns
        ----------
        A tuple containing the processed video frame and the sentence (subtitle) extracted from the frame.
        """
        try:
            frame = self.camera.get_frame()
        except RuntimeError as e:
            self.logger.warning(f"Frame capture failed: {e}")
            return None, ""

        current_time = time.time()
        frame, self.log_entries, self.time_freeze = self.process_frame(
            frame=frame,
            current_time=current_time
        )
        return frame, ' '.join(self.sentence)

    def process_frame(self, frame: np.ndarray, current_time: float) -> tuple[np.ndarray, list[str], float]:
        """
        Process a single frame to detect keypoints, make predictions, and update the sentence.

        Parameters
        ----------
        frame: The video frame to be processed.
        current_time: The current timestamp for tracking the processing timeline.

        Returns
        ----------
        A tuple containing the processed frame, updated log entries, and the latest freeze time.
        """
        vision = self.vision_utils

        results = vision.mediapipe_detection(frame, self.holistic) # Mediapipe detection
        keypoints = vision.extract_keypoints(results) # Extract keypoints

        # Append to sequence and maintain sliding window
        self.sequence.append(keypoints)
        self.sequence = self.sequence[-30:]  # Keep the last 30 frames

        # Predict once we have at least 15 frames
        if len(self.sequence) >= 15:
            res = self.model.predict(np.expand_dims(self.sequence, axis=0), verbose=0)[0]
            self.predictions.append(np.argmax(res))

            # Process predictions and update the sentence
            prediction_res = self.predict(res, self.actions)
            if prediction_res:
                self.time_freeze = current_time

        # Log the sentence after a freeze period
        if current_time - self.time_freeze > 4 and len(self.sentence) > 0:
            log_entry = ' '.join(self.sentence)
            self.log_entries = conversation_log(log_entry, start_time=self.start_time, log_entries=self.log_entries)
            self.sentence.clear()

        return frame, self.log_entries, self.time_freeze

    def predict(self, res: np.ndarray, actions: np.ndarray) -> str | None:
        """
        Process the model's output to update the sentence.

        Parameters
        ----------
        res: The model's prediction probabilities for each action.
        actions: The list of actions corresponding to the prediction indices.

        Returns
        ----------
        The predicted action as a string, or None if no action is confidently predicted.
        """
        threshold: float = 0.7
        high_confidence_threshold: float = 0.9

        # High-confidence immediate recognition
        if np.max(res) > high_confidence_threshold:
            predicted_action = actions[np.argmax(res)]
            if len(self.sentence) == 0 or predicted_action != self.sentence[-1]:
                self.sentence.append(predicted_action)
            return predicted_action

        # Fallback to consistency-based prediction
        if len(self.predictions) > 10 and np.unique(self.predictions[-10:])[0] == np.argmax(res):
            confidence = res[np.argmax(res)]
            if confidence >= threshold:
                predicted_action = actions[np.argmax(res)]
                # if len(self.sentence) == 0 or predicted_action != self.sentence[-1]:
                #     self.sentence.append(predicted_action)
                if len(self.sentence) > 0: 
                    if predicted_action != self.sentence[-1]:
                        self.sentence.append(predicted_action)
                else:
                    self.sentence.append(predicted_action)
                return predicted_action

        return None

    def release_resources(self) -> None:
        """
        Release resources and save logs.

        This method releases the camera and holistic resources and saves the log entries to a file.
        """
        self.logger.info("Releasing SignRecognition resources.")
        self.camera.release()
        if self.holistic:
            self.holistic.close()
        save_log(self.log_entries)
        self.logger.info("Resources released and logs saved.")
