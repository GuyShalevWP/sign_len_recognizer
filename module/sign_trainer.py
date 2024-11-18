from module.collect_signs import capture_sign_images
from module.collect_motion import capture_sign_video
from module.preprocess_sign import PreprocessSign
from module.model_trainer import ModelTrainer
from config.config_utils import ConfigManager, Config


def add_sign(config_file_path: str) -> None:
    """
    Adds a new sign to the dataset, updates the label dictionary, collects images or videos,
    and prepares for retraining the model with the new data.
    """
    config_manager = ConfigManager(config_file_path)
    config: Config = config_manager.load_config()

    while True:
        label_input = input("Enter the letter, number, or word to train (or type 'exit' to quit): ").strip().upper()
        if label_input == "EXIT":
            print("Exiting the process.")
            break

        existing_label = get_existing_label(label_input, config.sign_dict)
        if existing_label is not None:
            handle_existing_sign(label_input, existing_label, config)
            break
        else:
            if not handle_new_sign(label_input, config, config_manager):
                continue


def get_existing_label(label_input: str, sign_dict: dict[int, dict[str, object]]) -> int | None:
    """Checks if the sign already exists in the dictionary and returns its label."""
    return next((k for k, v in sign_dict.items() if v["val"] == label_input), None)


def handle_existing_sign(label_input: str, label: int, config: Config) -> None:
    """Handles the process for existing signs."""
    sign_data = config.sign_dict[label]
    sign_type = sign_data["type"]
    requires_expression = sign_data.get("requires_expression", False)
    requires_bposition = sign_data.get("requires_bposition", False)

    print(f"Sign '{label_input}' already exists with label {label} and type '{sign_type}'.")
    preprocess(
        config=config,
        label=label,
        label_input=label_input,
        sign_type=sign_type,
        requires_expression=requires_expression,
        requires_bposition=requires_bposition,
    )


def handle_new_sign(label_input: str, config: Config, config_manager: ConfigManager) -> bool:
    """Handles the process for new signs."""
    label = max(config.sign_dict.keys(), default=-1) + 1
    sign_type = get_sign_type()
    if sign_type is None:
        return 

    requires_expression = get_requires_expression(sign_type)
    if requires_expression is None:
        return 

    requires_bposition = get_requires_bposition(sign_type)
    if requires_bposition is None:
        return 

    config.sign_dict[label] = {
        "val": label_input,
        "type": sign_type,
        "requires_expression": requires_expression,
        "requires_bposition": requires_bposition,
    }
    config_manager.save_labels(config.sign_dict)

    preprocess(
        config=config,
        label=label,
        label_input=label_input,
        sign_type=sign_type,
        requires_expression=requires_expression,
        requires_bposition=requires_bposition,
    )
    return True


def get_sign_type() -> str | None:
    while True:
        response = input("Does the new sign include movement? (yes/no/back): ").strip().lower()
        if response == "yes":
            return "dyn"
        elif response == "no":
            return "st"
        elif response == "back":
            print("Returning to the sign input step...")
            return
        print("Invalid input. Please enter 'yes', 'no', or 'back'.")


def get_requires_expression(sign_type: str) -> bool | None:
    if sign_type == "dyn":
        while True:
            response = input("Facial expression needed? (yes/no/back): ").strip().lower()
            if response in {"yes", "no"}:
                return response == "yes"
            elif response == "back":
                print("Returning to the movement type step...")
                return
            print("Invalid input. Please enter 'yes', 'no', or 'back'.")
    return False


def get_requires_bposition(sign_type: str) -> bool | None:
    if sign_type == "dyn":
        while True:
            response = input("Body position important? (yes/no/back): ").strip().lower()
            if response in {"yes", "no"}:
                return response == "yes"
            elif response == "back":
                print("Returning to the movement type step...")
                return
            print("Invalid input. Please enter 'yes', 'no', or 'back'.")
    return False


def preprocess(config: Config, label: int, label_input: str, sign_type: str, requires_expression: bool, requires_bposition: bool) -> None:
    """Preprocesses the data and integrates collection steps."""
    preprocessor = PreprocessSign(landmarks_file_path=config.landmarks_file_path)

    if sign_type == "st":
        image_captured = capture_sign_images(
            label_index=label,
            label_name=label_input,
            example_image_path=config.example_image_path,
        )

        if not image_captured: 
            print(f"Failed to capture video for sign '{label_input}'. Aborting preprocessing.")
            return
        
        preprocessor.extract_st_landmarks()

    elif sign_type == "dyn":
        capture_sign_video(label_index=label)
        preprocessor.extract_dyn_landmarks(
            requires_expression=requires_expression,
            requires_bposition=requires_bposition,
        )

    print(f"Dataset created and saved for the sign '{label_input}'.")

    print("Retraining the model...")
    model_trainer = ModelTrainer(
        landmarks_file_path=config.landmarks_file_path,
        labels_dict=config.sign_dict
    )
    model_trainer.build_and_train(model_file_path=config.model_file_path)
    print(f"Model has been trained with the updated dataset for the sign '{label_input}'.")


# def preprocess_and_train(config: Config, label_input: str, sign_type: str, requires_expression: bool, requires_bposition: bool) -> None:
#     """Preprocesses the data and trains the model."""
#     print("Preprocessing the data...")
#     preprocessor = PreprocessSign(landmarks_file_path=config.landmarks_file_path)
#     if sign_type == "st":
#         preprocessor.extract_st_landmarks()
#     elif sign_type == "dyn":
#         preprocessor.extract_dyn_landmarks(
#             requires_expression=requires_expression, 
#             requires_bposition=requires_bposition
#         )

#     print(f"Dataset created and saved for the sign '{label_input}'.")


