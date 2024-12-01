# from module.collect_signs_vids import capture_sign_images
# from module.collect_motion import capture_sign_video
# from module.preprocess_sign import PreprocessSign
# from module.model_trainer import ModelTrainer

from module.model_trainer import train_model
from utils.logging_utils import setup_logger
from config.config_utils import ConfigManager, Config
from module.collect_signs import collect_keypoints_cam


logger = setup_logger(__name__)


def add_sign(config_file_path: str) -> None:
    """
    Adds new signs to the dataset, updates the label dictionary, collects images or videos,
    and prepares for retraining the model with the new data.
    """
    config_manager = ConfigManager(config_file_path)
    config: Config = config_manager.load_config()
    train_model(
                checkpoint_path=config.checkpoint_path,
                model_file_path=config.model_file_path,
                landmarks_file_path=config.landmarks_file_path,
                sign_dict=config.sign_dict
            )
    # while True:
    #     label_input = input("Enter the letter, number, or word to train (or type 'exit' to quit): ").strip().upper()
    #     if label_input == "EXIT":
    #         print("Exiting the process.")
    #         break

    #     if label_input in config.sign_dict.values():
    #         label = [k for k, v in config.sign_dict.items() if v == label_input][0]
    #     else:
    #         label = max(config.sign_dict.keys(), default=-1) + 1
    #         config.sign_dict[label] = label_input

    #     try:
    #         logger.info(f"Starting to train sign: {label_input}, index: {label}")
    #         print(f"Starting to train sign: {label_input}, index: {label}")

    #         # Collect keypoints for the current sign
    #         collect_keypoints_cam(
    #             label_name=label_input,
    #             example_image_path=config.example_image_path,
    #             landmarks_file_path=config.landmarks_file_path
    #         )

    #         # After collecting keypoints, ask if the user wants to add another sign
    #         while True:
    #             add_more = input("Would you like to add another sign? (yes/no): ").strip().lower()
    #             if add_more == "yes":
    #                 config_manager.save_labels(config.sign_dict)
    #                 break
    #             elif add_more == "no":
    #                 config_manager.save_labels(config.sign_dict)
    #                 train_model(
    #                     model_file_path=config.model_file_path,
    #                     landmarks_file_path=config.landmarks_file_path,
    #                     sign_dict=config.sign_dict
    #                 )
    #                 print("Training completed.")
    #                 return
    #             else:
    #                 print("Invalid input. Please enter 'yes' or 'no'.")
            

    #     except Exception as e:
    #         logger.error(f"An error occurred while collecting data for {label_input}: {e}")
    #         print(f"An error occurred while collecting data for {label_input}. Please try again.")
    #         # Ask the user if they want to retry or skip
    #         retry = input("Would you like to retry? (yes/no): ").strip().lower()
    #         if retry != "yes":
    #             print(f"Skipping {label_input}.")
    #             continue

