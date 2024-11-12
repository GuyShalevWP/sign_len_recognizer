import json
from pathlib import Path
from dataclasses import dataclass

@dataclass
class Config:
    sign_dict: dict[int, str]
    example_image_path: str
    landmarks_file_path: str
    model_file_path: str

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
        with open(self.json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Validate data structure
        if not isinstance(data, dict) or "sign_labels" not in data or "landmarks_file_path" not in data:
            raise ValueError("JSON data must contain 'sign_labels', 'example_image_path', 'landmarks_file_path', and 'model_file_path' keys.")

        # Return a Config object
        return Config(
            sign_dict={int(k): v for k, v in data["sign_labels"].items()},
            example_image_path=data["example_image_path"],
            landmarks_file_path=data["landmarks_file_path"],
            model_file_path=data["model_file_path"]
        )


    def save_labels(self, sign_dict: dict[int, str]) -> None:
        """
        Updates the sign labels in the JSON configuration file.

        :param sign_dict: The updated dictionary of labels to save.
        """
        # Load existing data from JSON file
        with open(self.json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Update the sign labels
        data["sign_labels"] = {str(k): v for k, v in sign_dict.items()}

        # Save updated data back to the JSON file
        try:
            with open(self.json_file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            print(f"Sign labels updated and saved to {self.json_file_path}.")
        except (UnicodeEncodeError, IOError) as e:
            raise RuntimeError(f"Error saving labels to JSON: {e}")
