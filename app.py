# from module.model_trainer import ModelTrainer
# from module.sign_recognition import SignLanguageRecognizer
# from module.collect_images import CollectImages
# from module.sign_translator import SignTranslator
import module

def main():

    module.add_sign()
    module.add_sign('./dict/labels_heb.pkl')

    # collect_img = CollectImages(99999)
    # collect_img.capture_images()

    # Initialize and extract landmarks, then save them for the model training step
    # create_dataset = PreprocessImages()
    # create_dataset.extract_landmarks()  # Run extraction

    # Initialize model trainer and proceed with training
    # model_train = ModelTrainer() 
    # model_train.build_and_train()

    # Instantiate and start the sign language recognizer
    # recognizer = SignLanguageRecognizer()
    # recognizer.start_recognition()

    # Instantiate and start the sign language translator
    # translator = SignTranslator()
    # translator.start_translation()


if __name__ == "__main__":
    main()
