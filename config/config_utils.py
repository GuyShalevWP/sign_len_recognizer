import json
from pathlib import Path
from dataclasses import dataclass

@dataclass
class Config:
    sign_dict: dict[int, dict[str, object]]  # Updated to store val and type as a dictionary for each label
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
        required_keys = {"sign_labels", "example_image_path", "landmarks_file_path", "model_file_path"}
        if not all(key in data for key in required_keys):
            raise ValueError(f"JSON data must contain the keys: {required_keys}.")

        # Parse the sign_labels into a dictionary of integers to dictionaries
        sign_dict = {
            int(k): {
                "val": v["val"], 
                "type": v["type"], 
                "requires_expression":v.get("requires_expression", False),
                "requires_bposition":v.get("requires_bposition", False)
            }
            for k, v in data["sign_labels"].items()
        }

        # Return a Config object
        return Config(
            sign_dict=sign_dict,
            example_image_path=data["example_image_path"],
            landmarks_file_path=data["landmarks_file_path"],
            model_file_path=data["model_file_path"]
        )

    def save_labels(self, sign_dict: dict[int, dict[str, str]]) -> None:
        """
        Updates the sign labels in the JSON configuration file.

        :param sign_dict: The updated dictionary of labels to save.
        """
        # Load existing data from JSON file
        with open(self.json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Update the sign labels with proper key conversion
        data["sign_labels"] = {
            str(k): {
                "val": v["val"], 
                "type": v["type"], 
                "requires_expression":v["requires_expression"],
                "requires_bposition":v["requires_bposition"]
            }
            for k, v in sign_dict.items()
        }

        # Save updated data back to the JSON file
        try:
            with open(self.json_file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            print(f"Sign labels updated and saved to {self.json_file_path}.")
        except (UnicodeEncodeError, IOError) as e:
            raise RuntimeError(f"Error saving labels to JSON: {e}")
