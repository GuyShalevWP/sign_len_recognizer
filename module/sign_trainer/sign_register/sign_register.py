from __future__ import annotations
from typing import TYPE_CHECKING
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox, QProgressDialog, QFileDialog

from module.sign_trainer.train_model.model_trainer import train_model
from utils.logging_utils import setup_logger
from utils.examples_utils import ExampleManager

if TYPE_CHECKING:
    from GUI.sign_trainer.sign_trainer_gui import SignTrainerWindow

logger = setup_logger(__name__)

class SignRegisterHandler:
    """
    Handles the registration of signs, including adding new signs to 
    the configuration and starting the collection process.
    """
    def __init__(self, window: SignTrainerWindow) -> None:
        """
        Initialize the SignRegisterHandler.

        Parameters
        ----------
        window : SignTrainerWindow
            The main window instance. Used to access and modify the window's state,
            such as current label, sign input, and configuration.
        """
        self.window = window

    def on_add_sign_clicked(self) -> None:
        """
        Handles the event when the 'Add Sign' button is clicked.

        Notes
        -----
        - Retrieves the label input from the user.
        - Validates the input and either:
          - Logs a warning and shows a message if input is empty.
          - Adds a new sign label to the configuration if it's a new sign.
          - If the sign already exists, it retrieves its index.
        - Disables the add sign button, hides the input area, and displays the 
          two new buttons ("Choose Videos", "Open Camera") so the user can choose how to proceed.
        - Shows a "Back to Input" button, allowing the user to return to the 
          sign-input stage if they wish to correct or change something.
        """
        label_input = self.window.sign_input.text().strip().upper()
        if not label_input:
            logger.warning("User attempted to add a sign without providing input.")
            QMessageBox.warning(self.window, "Warning", "Please enter a valid sign.")
            return

        # Check if sign already exists, else create a new entry
        if label_input in self.window.config.sign_dict.values():
            self.window.current_label_index = [
                k for k, v in self.window.config.sign_dict.items()
                if v == label_input
            ][0]
        else:
            self.window.current_label_index = max(
                self.window.config.sign_dict.keys(),
                default=-1
            ) + 1
            self.window.config.sign_dict[self.window.current_label_index] = label_input

        self.window.current_label_name = label_input
        self.window.config_manager.save_labels(self.window.config.sign_dict)

        # Disable and hide "Add Sign" button
        self.window.add_sign_btn.setEnabled(False)
        self.window.add_sign_btn.setVisible(False)

        # Hide input field
        self.window.sign_input.setVisible(False)

        # Show the two new buttons for choosing videos or opening camera
        self.window.choose_videos_btn.setVisible(True)
        self.window.open_camera_btn.setVisible(True)

        # Show the "Back to Input" button if it exists in the main GUI
        # (e.g., self.window.back_btn_stage1)
        self.window.back_btn_stage1.setVisible(True)

        # Optional: Clear the input field
        self.window.sign_input.clear()

        # Update instructions
        self.window.show_instructions(
            f"Sign '{label_input}' added. Choose an option (videos, camera) or go back."
        )

    def ask_add_more_signs(self) -> None:
        """
        Ask the user if they want to add more signs after the current collection is complete.

        Notes
        -----
        If the user chooses 'Yes':
        - Resets UI and states for adding a new sign.

        If the user chooses 'No':
        - Saves the current labels and trains the model.
        - Shows a message that training is completed.
        - Resets UI for a new session.
        """
        reply = QMessageBox.question(
            self.window, 
            "Add More Sign", 
            "Would you like to add another sign?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.window.config_manager.save_labels(self.window.config.sign_dict)
            
            # Re-enable and show the "Add Sign" components for a new sign
            self.window.sign_input.setVisible(True)
            self.window.add_sign_btn.setVisible(True)
            self.window.add_sign_btn.setEnabled(True)
            
            # Hide the "Choose Videos" and "Open Camera" buttons
            self.window.choose_videos_btn.setVisible(False)
            self.window.open_camera_btn.setVisible(False)

            # Hide the "Back to Input" button (returning fully to stage 1)
            self.window.back_btn_stage1.setVisible(False)
            
            # Clear states
            self.window.sign_input.setText("")
            self.window.show_instructions("Enter the sign you want to train and click 'Add Sign'")
            self.window.current_label_name = None
            self.window.example_image = None
            self.window.capturing = False
            self.window.sequence_counter = 0
            self.window.frame_counter = 0
        else:
            self.start_training()

    def start_training(self) -> None:
        """
        Start the training process and show a progress dialog to the user.
        """
        progress_dialog = QProgressDialog(
            "Please wait, training the model...", 
            "Cancel", 
            0, 
            100, 
            self.window
        )
        progress_dialog.setWindowModality(Qt.WindowModal)
        progress_dialog.setWindowTitle("Training Model")
        progress_dialog.setMinimumDuration(0)
        progress_dialog.setValue(0)

        def update_progress(percentage: int):
            """
            Callback to update the progress bar in the dialog.
            """
            progress_dialog.setValue(percentage)
            if percentage >= 100:
                progress_dialog.close()

        # Run the training process with a progress callback
        try:
            train_model(
                checkpoint_path=self.window.config.checkpoint_path,
                model_file_path=self.window.config.model_file_path,
                landmarks_file_path=self.window.config.landmarks_file_path,
                sign_dict=self.window.config.sign_dict,
                progress_callback=update_progress
            )
            QMessageBox.information(self.window, "Training Completed", "Model training completed successfully.")
        except Exception as e:
            logger.error(f"Error during training: {e}")
            QMessageBox.critical(self.window, "Training Error", f"An error occurred: {e}")
        finally:
            # Reset the UI for a fresh session
            self.window.show_instructions("Enter the sign you want to train and click 'Add Sign'")
            self.window.current_label_name = None
            self.window.example_image = None

            # Show the input and "Add Sign" button again
            self.window.sign_input.setVisible(True)
            self.window.add_sign_btn.setVisible(True)
            self.window.add_sign_btn.setEnabled(True)
            
            # Hide the "Choose Videos" and "Open Camera" buttons again
            self.window.choose_videos_btn.setVisible(False)
            self.window.open_camera_btn.setVisible(False)

            # Hide the "Back to Input" button as well (full reset to stage 1)
            self.window.back_btn_stage1.setVisible(False)
