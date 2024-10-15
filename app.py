from collect_imgs import ImageCollector
from create_dataset import DatasetCreator
from letter_trainer import LetterTrainer
from train_classifier import ModelTrainer
from inference_classifier import GestureRecognizer

def multipule_letter_trainer():
    # Initialize the LetterTrainer and start the process
    collector = ImageCollector()
    collector.collect_images()

    # Creates a dataset from images
    creator = DatasetCreator()
    creator.create_dataset()

    # Trains the program
    trainer = ModelTrainer()
    trainer.train_model() 

def run_letter_trainer():
    # Initialize the LetterTrainer and start the process
    trainer = LetterTrainer()
    trainer.add_letter()

    # Creates a dataset from images
    creator = DatasetCreator()
    creator.create_dataset()

    # Trains the program
    trainer = ModelTrainer()
    trainer.train_model() 

def recognize_signs():
    # Starts the recognition program
    recognizer = GestureRecognizer()
    recognizer.recognize()

if __name__ == "__main__":

    # multipule_letter_trainer()

    # run_letter_trainer()

    recognize_signs()

