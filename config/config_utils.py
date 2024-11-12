import json
from pathlib import Path
from dataclasses import dataclass

@dataclass
class Config:
    labels: dict[int, str]
    example_image_path: str
    landmarks_file_path: str
    model_file_path: str

class ConfigManager:
    def __init__(self, labels_dir: str) -> None:
        """
        Initializes the ConfigManager with the path to the JSON configuration file.

        :param labels_dir: Path to the JSON file containing label mappings and settings.
        """
        self.labels_path = Path(labels_dir)

    def load_config(self) -> Config:
        """
        Loads configuration data including labels and paths from a JSON file.

        :return: Config object with: sign_labels, example_image_path, landmarks_file_path, and model_file_path.
        """
        with open(self.labels_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Validate data structure
        if not isinstance(data, dict) or "sign_labels" not in data or "landmarks_file_path" not in data:
            raise ValueError("JSON data must contain 'sign_labels', 'example_image_path', 'landmarks_file_path', and 'model_file_path' keys.")

        # Return a Config object
        return Config(
            labels={int(k): v for k, v in data["sign_labels"].items()},
            example_image_path=data["example_image_path"],
            landmarks_file_path=data["landmarks_file_path"],
            model_file_path=data["model_file_path"]
        )


    def save_labels(self, labels_dict: dict[int, str]) -> None:
        """
        Updates the sign labels in the JSON configuration file.

        :param labels_dict: The updated dictionary of labels to save.
        """
        # Load existing data from JSON file
        with open(self.labels_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Update the sign labels
        data["sign_labels"] = {str(k): v for k, v in labels_dict.items()}

        # Save updated data back to the JSON file
        try:
            with open(self.labels_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            print(f"Sign labels updated and saved to {self.labels_path}.")
        except (UnicodeEncodeError, IOError) as e:
            raise RuntimeError(f"Error saving labels to JSON: {e}")
