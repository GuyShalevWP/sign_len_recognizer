import os
import pickle

class LetterTrainer:
    def __init__(self, data_dir='./data', model_file='./models/model.p', dataset_file='./datasets/data.pickle', labels_dict_file='./label_dict/labels_dict.pickle'):
        self.data_dir = data_dir
        self.model_file = model_file
        self.dataset_file = dataset_file
        self.labels_dict_file = labels_dict_file
        self.labels_dict = self.load_labels()
        print("Current labels dictionary:", self.labels_dict)

    def load_labels(self):
        if os.path.exists(self.labels_dict_file):
            print(f"Loading label dictionary from {self.labels_dict_file}...")
            with open(self.labels_dict_file, 'rb') as f:
                return pickle.load(f)
        else:
            print(f"No existing label dictionary found. Initializing a new one.")
            return {}

    def save_labels(self):
        with open(self.labels_dict_file, 'wb') as f:
            pickle.dump(self.labels_dict, f)
        print(f"Label dictionary saved to {self.labels_dict_file}.")

    def add_letter(self):
        # Defer the import to avoid circular dependency
        from modules import ImageCollector, DatasetCreator, ModelTrainer

        # Get the letter from the user
        letter = input("Enter the letter you want to teach (A-Z): ").upper()

        # Check if the letter is already in the label dictionary
        if letter in self.labels_dict.values():
            label = [k for k, v in self.labels_dict.items() if v == letter][0]
        else:
            # Assign a new numeric label for the letter
            label = max([int(k) for k in self.labels_dict.keys()] + [-1]) + 1
            self.labels_dict[label] = letter
            self.save_labels()

        # Collect images for the new letter (pass the label directly)
        collector = ImageCollector(data_dir=self.data_dir, dataset_size=100)
        collector.collect_images(class_number=label)  # Collect images for the current letter

        # Update the dataset
        print("Updating dataset...")
        creator = DatasetCreator(data_dir=self.data_dir)
        creator.create_dataset()

        # Retrain the model with the new dataset
        print("Retraining the model...")
        trainer = ModelTrainer(data_file=self.dataset_file)
        trainer.train_model()

        print(f"Letter '{letter}' has been successfully added and the model has been updated!")
