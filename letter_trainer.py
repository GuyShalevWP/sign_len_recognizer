import os
import cv2
from collect_imgs import ImageCollector
from create_dataset import DatasetCreator
from train_classifier import ModelTrainer
import pickle

class LetterTrainer:
    def __init__(self, data_dir='./data', model_file='model.p', dataset_file='data.pickle'):
        """
        Initializes the LetterTrainer with paths to the dataset, model, and data directory.

        :param data_dir: Directory where images for each class are stored.
        :param model_file: Path to the trained model file.
        :param dataset_file: Path to the dataset file (pickle).
        """
        self.data_dir = data_dir
        self.model_file = model_file
        self.dataset_file = dataset_file
        self.labels_dict = self.load_labels()  # Load existing labels from dataset or initialize a new one

    def load_labels(self):
        """
        Load existing labels from the dataset, if available. Otherwise, initialize a new labels dictionary.
        """
        if os.path.exists(self.dataset_file):
            with open(self.dataset_file, 'rb') as f:
                dataset = pickle.load(f)
            existing_labels = set(dataset['labels'])
            label_map = {i: chr(65 + i) for i in range(len(existing_labels))}
            return label_map
        else:
            return {}  # Empty dictionary if no dataset exists

    def add_letter(self):
        """
        Main function to add or improve a letter in the dataset.
        It asks the user for a letter and starts collecting images for it.
        """
        letter = input("Enter the letter you want to teach (A-Z): ").upper()

        # Check if the letter is already in the dataset
        if letter in self.labels_dict.values():
            print(f"Letter '{letter}' already exists in the dataset. Adding more samples to improve the model.")
            label = [k for k, v in self.labels_dict.items() if v == letter][0]
        else:
            # Add the new letter to the label dictionary
            label = len(self.labels_dict)
            self.labels_dict[label] = letter
            print(f"Letter '{letter}' is new. Starting the collection process.")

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

