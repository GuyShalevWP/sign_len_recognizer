import pickle

from module.collect_images import CollectImages
from module.preprocess_images import PreprocessImages  # Import PreprocessImages
from module.model_trainer import ModelTrainer  # Import ModelTrainer
from utils.initializers_util import initialize_labels

class SignTrainer:
    def __init__(self, labels_dir='./dict/labels_eng.pkl'):
        """
        Initializes the SignTrainer class, handling the setup of directories, loading labels, 
        and preparing paths for model, dataset, and labels dictionary files.

        :param labels_dir: Path to the pickle file used for storing labels.
        """
        self.labels_dir = labels_dir  # Path to the pickle file for storing labels.
        self.labels_dict = initialize_labels(labels_dir)  # Load or initialize labels
        self.label_input = input("Enter the letter, number, or word to train: ")  # Prompt for the new sign label
        print("Current labels dictionary:", self.labels_dict)

    def save_labels(self):
        """
        Saves the current labels dictionary to a pickle file for persistence.
        """
        with open(self.labels_dir, 'wb') as f:
            pickle.dump(self.labels_dict, f)
        print(f"Label dictionary saved to {self.labels_dir}.")

    def add_sign(self):
        """
        Adds a new sign to the dataset, updates the label dictionary, collects images, 
        and prepares for retraining the model with the new data.
        """
        sign = self.label_input.upper()  # Ensure the sign label is uppercase

        # Check if the sign already exists in the labels dictionary
        if sign in self.labels_dict.values():
            # Retrieve the existing label code for the sign
            label = [k for k, v in self.labels_dict.items() if v == sign][0]
            print(f"Sign '{sign}' already exists with label {label}.")
        else:
            # Assign a new numeric label for the sign
            label = max(self.labels_dict.keys(), default=-1) + 1
            self.labels_dict[label] = sign
            self.save_labels()  # Save the updated labels dictionary
            print(f"New label '{label}' assigned to sign '{sign}'.")

        # Step 1: Initialize CollectImages with the label and data directory
        collector = CollectImages(label_indx=label, label_name=sign)
        collector.capture_images()

        # Step 2: Initialize PreprocessImages to create dataset
        create_dataset = PreprocessImages()
        create_dataset.extract_landmarks()
        
        print(f"Dataset created and saved for the sign '{sign}'.")

        # Step 3: Initialize ModelTrainer to train the model with the new data
        model_train = ModelTrainer()  # Initialize ModelTrainer
        model_train.build_and_train()  # Train the model with the updated dataset
        print(f"Model has been trained with the updated dataset for the sign '{sign}'.")
