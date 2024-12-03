import json
from pathlib import Path
from dataclasses import dataclass

from utils.logging_utils import setup_logger

logger = setup_logger(__name__)

@dataclass
class Config:
    rtl: bool
    sign_dict: dict[int, str]
    example_image_path: str
    landmarks_file_path: str
    model_file_path: str
    checkpoint_path: str

class ConfigManager:
    def __init__(self, config_file_path: str) -> None:
        """
        Initializes the ConfigManager with the path to the JSON configuration file.

        :param config_file_path: Path to the JSON file containing label mappings and settings.
        """
        self.json_file_path = Path(config_file_path)

    def load_config(self) -> Config:
        """
        Loads configuration data including labels and paths from a JSON file.

        :return: Config object with: sign_labels, example_image_path, landmarks_file_path, and model_file_path.
        """
        try:
            with open(self.json_file_path, 'r', encoding='utf-8') as f:
                settings = json.load(f)

            # Validate settings structure
            required_keys = {"sign_labels", "example_image_path", "landmarks_file_path", "model_file_path","checkpoint_path"}
            if not all(key in settings for key in required_keys):
                logger.error(f"Data must contain the keys: {required_keys}.")
                raise ValueError(f"Data must contain the keys: {required_keys}.")

            # Parse the sign_labels into a dictionary of integers to values
            sign_dict = {int(k): str(v) for k, v in settings["sign_labels"].items()}

            rtl = settings.get("rtl", False)
            # Return a Config object
            return Config(
                language=rtl,
                sign_dict=sign_dict,
                example_image_path=settings["example_image_path"],
                landmarks_file_path=settings["landmarks_file_path"],
                model_file_path=settings["model_file_path"],
                checkpoint_path=settings["checkpoint_path"]
            )
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.warning(f"Couldn't load configuration file")
            logger.error(f"Error loading configuration file: {e}")
            raise RuntimeError(f"Error loading configuration file: {e}")

    def save_labels(self, sign_dict: dict[int, str]) -> None:
        """
        Updates the sign labels in the JSON configuration file.

        :param sign_dict: The updated dictionary of labels to save.
        """
        try:
            # Load existing settings from JSON file
            with open(self.json_file_path, 'r', encoding='utf-8') as f:
                settings = json.load(f)

            # Update the sign_labels with a simplified format
            settings["sign_labels"] = {str(k): v for k, v in sign_dict.items()}

            # Save updated sign_labels back to the JSON file
            with open(self.json_file_path, 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=4)

            logger.info(f"A new sign has neen registered to {self.json_file_path}.")
        except (UnicodeEncodeError, IOError) as e:
            logger.warning(f"Couldn't save new label")
            logger.error(f"Error saving labels to configuration file: {e}")
            raise RuntimeError(f"Error saving labels to configuration file: {e}")
