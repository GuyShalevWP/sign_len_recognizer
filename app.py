from collect_imgs import ImageCollector
from create_dataset import DatasetCreator
from train_classifier import ModelTrainer
from inference_classifier import GestureRecognizer

if __name__ == "__main__":
    # Uncomment the steps you want to run

    # Step 1: Collect Images
    # collector = ImageCollector()
    # collector.collect_images()

    # Step 2: Create Dataset
    # creator = DatasetCreator()
    # creator.create_dataset()

    # Step 3: Train Model
    # trainer = ModelTrainer()
    # trainer.train_model()

    # Step 4: Gesture Recognition
    recognizer = GestureRecognizer()
    recognizer.recognize()
