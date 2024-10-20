from modules import GestureRecognizer, ModelTrainer

def train_model():
    trainer = ModelTrainer()
    trainer.train_model()

def multipule_letter_trainer():
    from modules import ImageCollector, DatasetCreator, ModelTrainer

    collector = ImageCollector()
    collector.collect_images()

    creator = DatasetCreator()
    creator.create_dataset()

    trainer = ModelTrainer()
    trainer.train_model()

def run_letter_trainer():
    from modules import LetterTrainer, DatasetCreator, ModelTrainer

    trainer = LetterTrainer()
    trainer.add_letter()

    creator = DatasetCreator()
    creator.create_dataset()

    trainer = ModelTrainer()
    trainer.train_model()

def recognize_signs():
    recognizer = GestureRecognizer()
    recognizer.recognize()

if __name__ == "__main__":
    
    # run_letter_trainer()

    train_model() # First, ensure the model is trained

    recognize_signs() # Then, recognize signs
