"""A utility class to manage camera operations, including initialization, frame capture, and resource release."""
import cv2
from utils.logging_utils import setup_logger
import numpy as np

class CameraHandler:
    def __init__(self, device_index: int=0) -> None:
        """
        Initialize the camera handler with a specified device index.

        Parameters
        ----------
        device_index: The index of the camera to use (default is 0).

        Raises
        ----------
        RuntimeError: If the camera cannot be opened.
        """
        self.logger = setup_logger(name=__name__)
        self.device_index: int = device_index
        self.logger.info(f"Initializing camera with device index {device_index}.")
        
        self.cap = cv2.VideoCapture(device_index)
        if not self.cap.isOpened():
            error_message = f"Failed to open camera with device index {device_index}. Ensure the camera is connected and not in use."
            self.logger.error(error_message)
            raise RuntimeError(error_message)

    def get_frame(self) -> np.ndarray:
        """
        Capture a frame from the camera.
        Returns:
            frame (numpy.ndarray): The captured frame.
        Raises:
            RuntimeError: If a frame cannot be captured.
        """
        ret, frame = self.cap.read()
        if not ret:
            error_message = "Failed to capture frame from the camera. Check the camera connection."
            self.logger.error(error_message)
            raise RuntimeError(error_message)
        self.logger.debug("Captured a frame successfully.")
        return frame

    def release(self) -> None:
        """
        Release the camera resource.
        """
        if self.cap.isOpened():
            self.logger.info("Releasing camera resource.")
            self.cap.release()
        else:
            self.logger.warning("Attempted to release a camera that was not opened.")
