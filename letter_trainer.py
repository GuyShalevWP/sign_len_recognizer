import os
import pickle
from collect_imgs import ImageCollector
from create_dataset import DatasetCreator
from train_classifier import ModelTrainer

class LetterTrainer:
    def __init__(self, data_dir='./data', model_file='model.p', dataset_file='data.pickle', labels_dict_file='labels_dict.pickle'):
        """
        Initializes the LetterTrainer with paths to the dataset, model, data directory, and label dictionary.

        :param data_dir: Directory where images for each class are stored.
        :param model_file: Path to the trained model file.
        :param dataset_file: Path to the dataset file (pickle).
        :param labels_dict_file: Path to the labels dictionary file.
        """
        self.data_dir = data_dir
        self.model_file = model_file
        self.dataset_file = dataset_file
        self.labels_dict_file = labels_dict_file
        self.labels_dict = self.load_labels()  # Load existing labels or initialize a new one
        print("Current labels dictionary:", self.labels_dict)

    def load_labels(self):
        """
        Load existing label-to-letter dictionary from labels_dict.pickle if it exists.
        If it doesn't exist, initialize a new empty dictionary.
        """
        if os.path.exists(self.labels_dict_file):
            print(f"Loading label dictionary from {self.labels_dict_file}...")
            with open(self.labels_dict_file, 'rb') as f:
                return pickle.load(f)  # Load the label dictionary
        else:
            print(f"No existing label dictionary found. Initializing a new one.")
            return {}  # Return an empty dictionary if no file is found

    def save_labels(self):
        """
        Save the current label-to-letter dictionary to the labels_dict.pickle file.
        """
        with open(self.labels_dict_file, 'wb') as f:
            pickle.dump(self.labels_dict, f)
        print(f"Label dictionary saved to {self.labels_dict_file}.")

    def add_letter(self):
        """
        Main function to add or improve a letter in the dataset.
        It asks the user for a letter and starts collecting images for it.
        """
        letter = input("Enter the letter you want to teach (A-Z): ").upper()

        # Check if the letter is already in the dataset
        if letter in self.labels_dict.values():
            label = [k for k, v in self.labels_dict.items() if v == letter][0]
        else:
            # Find the next available numeric label
            label = max([int(k) for k in self.labels_dict.keys()] + [-1]) + 1
            self.labels_dict[label] = letter
            self.save_labels()  # Save the updated dictionary after adding a new letter

        # Collect images for the given letter
        class_dir = os.path.join(self.data_dir, str(label))
        if not os.path.exists(class_dir):
            os.makedirs(class_dir)

        collector = ImageCollector(data_dir=self.data_dir, number_of_classes=1, dataset_size=100)
        collector.collect_images()  # Collect images for this specific letter

        # Create or update the dataset
        print("Updating dataset...")
        creator = DatasetCreator(data_dir=self.data_dir)
        creator.create_dataset()

        # Retrain the model with the updated dataset
        print("Retraining the model...")
        trainer = ModelTrainer(data_file=self.dataset_file)
        trainer.train_model()

        print(f"Letter '{letter}' has been successfully added and the model has been updated!")
