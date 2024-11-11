import pickle

from module.collect_images import CollectImages
from module.preprocess_images import PreprocessImages
from module.model_trainer import ModelTrainer
from utils.initializers_util import initialize_labels

def save_labels(labels_dict, labels_dir):
    """
    Saves the current labels dictionary to a pickle file for persistence.
    
    :param labels_dict: The dictionary of labels to save.
    :param labels_dir: Path to the pickle file for storing labels.
    """
    with open(labels_dir, 'wb') as f:
        pickle.dump(labels_dict, f)
    print(f"Label dictionary saved to {labels_dir}.")

def add_sign(labels_dir='./dict/eng/labels_eng.pkl'):
    """
    Adds a new sign to the dataset, updates the label dictionary, collects images, 
    and prepares for retraining the model with the new data.

    :param labels_dir: Path to the pickle file used for storing labels.
    """
    # Load or initialize labels
    labels_dict = initialize_labels(labels_dir)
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
        save_labels(labels_dict, labels_dir)  # Save the updated labels dictionary
        print(f"New label '{label}' assigned to sign '{label_input}'.")

    # Step 1: Collect images for the new sign
    collector = CollectImages(label_indx=label, label_name=label_input)
    collector.capture_images()

    # Step 2: Preprocess images to create the dataset
    create_dataset = PreprocessImages()
    create_dataset.extract_landmarks()
    
    print(f"Dataset created and saved for the sign '{label_input}'.")

    # Step 3: Train the model with the new data
    model_train = ModelTrainer()
    model_train.build_and_train()
    print(f"Model has been trained with the updated dataset for the sign '{label_input}'.")
