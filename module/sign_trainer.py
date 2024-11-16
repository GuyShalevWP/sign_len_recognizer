from module.collect_signs import capture_sign_images
from module.collect_motion import capture_sign_video
from module.preprocess_sign import PreprocessSign
from module.model_trainer import ModelTrainer
from config.config_utils import ConfigManager, Config


def add_sign(config_file_path: str) -> None:
    """
    Adds a new sign to the dataset, updates the label dictionary, collects images or videos,
    and prepares for retraining the model with the new data.

    :param config_file_path: Path to the JSON file containing label mappings and landmarks save path.
    """
    # Load labels and landmarks save path from config
    config_manager = ConfigManager(config_file_path)
    config: Config = config_manager.load_config()

    while True:  # Main loop for adding a new sign
        label_input = input("Enter the letter, number, or word to train (or type 'exit' to quit): ").strip().upper()

        if label_input == "EXIT":
            print("Exiting the process.")
            break  # Exit the function if the user types 'exit'

        print("Current labels dictionary:", config.sign_dict)

        # Check if the sign already exists in the labels dictionary
        existing_label = next((k for k, v in config.sign_dict.items() if v["val"] == label_input), None)
        if existing_label is not None:
            existing_type = config.sign_dict[existing_label]["type"]
            print(f"Sign '{label_input}' already exists with label {existing_label} and type '{existing_type}'.")

            # Collect new data based on the type
            if existing_type == "st":
                print("Collecting images for the static sign...")
                capture_sign_images(label_index=existing_label, label_name=label_input, example_image_path=config.example_image_path)
            elif existing_type == "dyn":
                print("Collecting video for the dynamic sign...")
                capture_sign_video(label_index=existing_label)  # Pass parameters as needed
        else:
            # Assign a new numeric label for the sign
            label = max(config.sign_dict.keys(), default=-1) + 1
            while True:
                movement_response = input("Does the new sign include movement? (yes/no or type 'back' to re-enter the sign): ").strip().lower()
                if movement_response == "back":
                    print("Returning to the sign input step...")
                    break  # Break this loop and return to the label_input step

                elif movement_response == "yes":
                    sign_type: str = "dyn"
                    config.sign_dict[label] = {"val": label_input, "type": sign_type}
                    config_manager.save_labels(config.sign_dict)  # Save the updated labels dictionary
                    print(f"New label '{label}' assigned to sign '{label_input}' with type '{sign_type}'.")
                    print("Collecting video for the dynamic sign...")
                    capture_sign_video(label_index=label)  # Pass parameters as needed
                    break

                elif movement_response == "no":
                    sign_type: str = "st"
                    config.sign_dict[label] = {"val": label_input, "type": sign_type}
                    config_manager.save_labels(config.sign_dict)  # Save the updated labels dictionary
                    print(f"New label '{label}' assigned to sign '{label_input}' with type '{sign_type}'.")
                    print("Collecting images for the static sign...")
                    capture_sign_images(label_index=label, label_name=label_input, example_image_path=config.example_image_path)
                    break

                else:
                    print("Invalid input. Please enter 'yes', 'no', or 'back'.")
        # Exit the main loop after data collection
        break

    # # Step 2: Preprocess the data to create the dataset
    # create_dataset = PreprocessSign(landmarks_file_path=config.landmarks_file_path)
    # create_dataset.extract_landmarks()  # Ensure this handles both static and dynamic data
    # print(f"Dataset created and saved for the sign '{label_input}'.")

    # # Step 3: Train the model with the new data
    # model_train = ModelTrainer(landmarks_file_path=config.landmarks_file_path, labels_dict=config.sign_dict)
    # model_train.build_and_train(model_file_path=config.model_file_path)
    # print(f"Model has been trained with the updated dataset for the sign '{label_input}'.")
