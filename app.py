# from module.model_trainer import ModelTrainer

# from module.sign_recognition import SignLanguageRecognizer
# from module.collect_signs import CollectSigns
# from module.sign_translator import start_translation
# from module.test import start_translation
import module
# from module.collect_motion import capture_sign_video

from module.collect_signs import collect_keypoints_cam
from module.sign_translator import run_real_time_recognition

def main():

    # Collect keypoints
    # collect_keypoints_cam('config\eng\labels_eng.json')

    # module.add_sign()
    module.add_sign('./config/eng/labels_eng.json')
    # module.add_sign('./config/heb/labels_heb.json')
    # run_real_time_recognition('./config/eng/labels_eng.json')



    # collect_img = CollectSigns(99999)
    # collect_img.capture_images()

    # Initialize and extract landmarks, then save them for the model training step
    # create_dataset = PreprocessSign()
    # create_dataset.extract_landmarks()  # Run extraction

    # Initialize model trainer and proceed with training
    # model_train = ModelTrainer() 
    # model_train.build_and_train()

    # Instantiate and start the sign language recognizer
    # recognizer = SignLanguageRecognizer('./config/eng/labels_eng.json')
    # recognizer.start_recognition()

    # Instantiate and start the sign language translator
    # start_translation('./config/eng/labels_eng.json')

    # Initialize motion caption
    # capture_sign_video()



if __name__ == "__main__":
    main()
