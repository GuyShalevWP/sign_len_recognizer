from module.collect_signs import capture_sign_images
from module.preprocess_sign import PreprocessSign
from module.model_trainer import ModelTrainer
from config.config_utils import ConfigManager, Config

def add_sign(config_file_path: str) -> None:
    """
    Adds a new sign to the dataset, updates the label dictionary, collects images, 
    and prepares for retraining the model with the new data.

    :param config_file_path: Path to the JSON file containing label mappings and landmarks save path.
    """
    # Load labels and landmarks save path from config
    config_manager = ConfigManager(config_file_path)
    config: Config = config_manager.load_config()

    label_input = input("Enter the letter, number, or word to train: ").upper()
    print("Current labels dictionary:", config.sign_dict)

    # Check if the sign already exists in the labels dictionary
    if label_input in config.sign_dict.values():
        # Retrieve the existing label code for the sign
        label = [k for k, v in config.sign_dict.items() if v == label_input][0]
        print(f"Sign '{label_input}' already exists with label {label}.")
    else:
        # Assign a new numeric label for the sign
        label = max(config.sign_dict.keys(), default=-1) + 1
        config.sign_dict[label] = label_input
        config_manager.save_labels(config.sign_dict)  # Save the updated labels dictionary
        print(f"New label '{label}' assigned to sign '{label_input}'.")

    # Step 1: Collect images for the new sign
    capture_sign_images(label_index=label, label_name=label_input, example_image_path=config.example_image_path)

    # Step 2: Preprocess images to create the dataset
    create_dataset = PreprocessSign(landmarks_file_path=config.landmarks_file_path)
    create_dataset.extract_landmarks()
    print(f"Dataset created and saved for the sign '{label_input}'.")

    # Step 3: Train the model with the new data
    model_train = ModelTrainer(landmarks_file_path=config.landmarks_file_path, labels_dict=config.sign_dict)
    model_train.build_and_train(model_file_path=config.model_file_path)
    print(f"Model has been trained with the updated dataset for the sign '{label_input}'.")
