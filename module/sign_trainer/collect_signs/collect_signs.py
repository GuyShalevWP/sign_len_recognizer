from __future__ import annotations
import os
import numpy as np
from PySide6.QtCore import QTimer
from typing import TYPE_CHECKING
from utils.logging_utils import setup_logger

if TYPE_CHECKING:
    from GUI.sign_trainer.sign_trainer_gui import SignTrainerWindow

logger = setup_logger(__name__)

class CollectSignsHandler:
    """
    Handles the collection of sign data (keypoints) from the camera feed,
    manages the countdown between sequences, and updates the UI with progress.
    """

    def __init__(self, window: SignTrainerWindow) -> None:
        """
        Initialize the CollectSignsHandler.

        Parameters
        ----------
        window : SignTrainerWindow
            The main window instance that this handler interacts with.
            Used to access and modify the window's state (e.g., capturing flags, 
            frame counters, current sign name, etc.).
        """
        self.window = window

    def collect_keypoints(self, results) -> None:
        """
        Collect keypoints from the current frame and save them.

        Parameters
        ----------
        results : Any
            The results object returned by MediaPipe containing landmark detection data.
            This is typically a MediaPipe `Holistic` results object.

        Notes
        -----
        - Extract keypoints from the results and save them as a `.npy` file.
        - Update frame counters and UI labels accordingly.
        - If a sequence is completed, either start the countdown for the next sequence 
          or finalize data collection if all sequences are done.
        """
        sequence_dir = os.path.join(
            self.window.landmarks_dir, 
            self.window.current_label_name, 
            str(self.window.sequence_counter)
        )
        os.makedirs(sequence_dir, exist_ok=True)

        # Extract and save keypoints
        keypoints = self.window.vision.extract_keypoints(results)
        npy_path = os.path.join(sequence_dir, f"{self.window.frame_counter}.npy")
        np.save(npy_path, np.array(keypoints))

        self.window.frame_counter += 1
        self.window.frame_count_label.setText(
            f"Sequence {self.window.sequence_counter + 1}/{self.window.num_sequences}, Frame {self.window.frame_counter}/{self.window.sequence_length}"
        )

        # Check if current sequence is complete
        if self.window.frame_counter >= self.window.sequence_length:
            self.window.frame_counter = 0
            self.window.sequence_counter += 1
            self.window.capturing = False

            # If more sequences left, start a new countdown, else finish
            if self.window.sequence_counter < self.window.num_sequences:
                self.start_countdown("Next sequence in", 3)
            else:
                self.window.frame_count_label.setText("Collecting Completed")
                self.window.register_handler.ask_add_more_signs()

    def start_countdown(self, text: str, seconds: int) -> None:
        """
        Start a countdown before starting the next sequence.

        Parameters
        ----------
        text : str
            The text to display with the countdown (e.g., "Starting in" or "Next sequence in").
        seconds : int
            The number of seconds for the countdown.
        """
        self.window.countdown_active = True
        self.window.countdown_value = seconds
        self.window.show_instructions(f"{text} {self.window.countdown_value}")
        QTimer.singleShot(1000, lambda: self.update_countdown(text))

    def update_countdown(self, text: str) -> None:
        """
        Update the countdown by reducing the time by one second and updating the instructions.

        Parameters
        ----------
        text : str
            The text displayed with the countdown.

        Notes
        -----
        When the countdown reaches zero, capturing starts, and an info log is recorded 
        indicating that data collection is starting for the current sign.
        """
        self.window.countdown_value -= 1
        if self.window.countdown_value > 0:
            self.window.show_instructions(f"{text} {self.window.countdown_value}")
            QTimer.singleShot(1000, lambda: self.update_countdown(text))
        else:
            self.window.countdown_active = False
            self.window.capturing = True
            self.window.show_instructions(f"Collecting data for {self.window.current_label_name}...")
