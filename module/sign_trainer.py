from module.collect_signs import capture_sign_images
from module.preprocess_sign import PreprocessSign
from module.model_trainer import ModelTrainer
from config.config_utils import ConfigManager

def add_sign(labels_dir: str) -> None:
    """
    Adds a new sign to the dataset, updates the label dictionary, collects images, 
    and prepares for retraining the model with the new data.

    :param labels_dir: Path to the JSON file containing label mappings and landmarks save path.
    """
    # Load labels and landmarks save path from config
    config = ConfigManager(labels_dir)
    labels_dict, example_image_path, landmarks_save_path, model_save_path = config.load_config()
    label_input = input("Enter the letter, number, or word to train: ").upper()
    print("Current labels dictionary:", labels_dict)

    # Check if the sign already exists in the labels dictionary
    if label_input in labels_dict.values():
        # Retrieve the existing label code for the sign
        label = [k for k, v in labels_dict.items() if v == label_input][0]
        print(f"Sign '{label_input}' already exists with label {label}.")
    else:
        # Assign a new numeric label for the sign
        label = max(labels_dict.keys(), default=-1) + 1
        labels_dict[label] = label_input
        config.save_labels(labels_dict)  # Save the updated labels dictionary
        print(f"New label '{label}' assigned to sign '{label_input}'.")

    # Step 1: Collect images for the new sign
    capture_sign_images(label_index=label, label_name=label_input, example_image_path=example_image_path)

    # Step 2: Preprocess images to create the dataset
    create_dataset = PreprocessSign(landmarks_save_path=landmarks_save_path)
    create_dataset.extract_landmarks()
    print(f"Dataset created and saved for the sign '{label_input}'.")

    # Step 3: Train the model with the new data
    model_train = ModelTrainer(landmarks_save_path=landmarks_save_path, labels_dict=labels_dict)
    model_train.build_and_train(model_save_path=model_save_path)
    print(f"Model has been trained with the updated dataset for the sign '{label_input}'.")
