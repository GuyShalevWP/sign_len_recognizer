import json
from pathlib import Path

class ConfigManager:
    def __init__(self, labels_dir: str) -> None:
        """
        Initializes the ConfigManager with the path to the JSON configuration file.

        :param labels_dir: Path to the JSON file containing label mappings and settings.
        """
        self.labels_path = Path(labels_dir)

    def load_config(self) -> tuple[dict[int, str], str, str, str]:
        """
        Loads configuration data including labels and paths from a JSON file.

        :return: Tuple containing the sign labels dictionary, example image path, and the path for landmarks_save_path.
        """
        with open(self.labels_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Validate data structure
        if not isinstance(data, dict) or "sign_labels" not in data or "landmarks_save_path" not in data:
            raise ValueError("JSON data must contain 'sign_labels' and 'landmarks_save_path' keys.")

        # Extract values from JSON
        landmarks_save_path: str = data["landmarks_save_path"]
        example_image_path: str = data["example_image_path"]
        model_save_path: str = data["model_save_path"]
        labels: dict[int, str] = {int(k): v for k, v in data["sign_labels"].items()}
        return labels, example_image_path, landmarks_save_path, model_save_path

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
