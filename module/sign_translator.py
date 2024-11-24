import cv2
import tensorflow as tf
import mediapipe as mp
import numpy as np

from config.config_utils import Config, ConfigManager
from utils.vision_utils import VisionUtils


def prob_viz(res, actions, input_frame):
    colors = [(int(255/(i+1)), int(255/((i+2)%3 + 1)), int(255/((i+3)%3 + 1))) for i in range(len(actions))]
    output_frame = input_frame.copy()
    for num, prob in enumerate(res):
        cv2.rectangle(output_frame, (0,60+num*40), (int(prob*100), 90+num*40), colors[num], -1)
        cv2.putText(output_frame, actions[num], (0, 85+num*40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2, cv2.LINE_AA)
        
    return output_frame

def test_in_real_time(config_file_path):
    config_manager = ConfigManager(config_file_path)
    config: Config = config_manager.load_config()
    actions = np.array(list(config.sign_dict.values()))
    print(actions)
    vision = VisionUtils()
    mp_holistic = mp.solutions.holistic
    model = tf.keras.models.load_model('model\eng\sign_language.keras')

    # 1. New detection variables
    sequence, sentence, predictions = [], [], []
    threshold = 0.6

    cap = cv2.VideoCapture(0)
    # Set mediapipe model 
    with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Mediapipe detection and visualization
            image, results = vision.mediapipe_detection(frame, holistic)
            vision.draw_styled_landmarks(image, results)
            
            # Extract keypoints and make predictions
            keypoints = vision.extract_keypoints(results)
            sequence.append(keypoints)
            sequence = sequence[-30:]
            
            if len(sequence) == 30:
                res = model.predict(np.expand_dims(sequence, axis=0))[0]
                print(actions[np.argmax(res)])
                predictions.append(np.argmax(res))
                
                # Confidence threshold filtering
                if np.unique(predictions[-10:])[0] == np.argmax(res): 
                    if res[np.argmax(res)] > threshold: 
                        if len(sentence) > 0:
                            if actions[np.argmax(res)] != sentence[-1]:
                                sentence.append(actions[np.argmax(res)])
                        else:
                            sentence.append(actions[np.argmax(res)])

                if len(sentence) > 5: 
                    sentence = sentence[-5:]

                # Viz probabilities
                image = prob_viz(res, actions, image)
                
            cv2.rectangle(image, (0,0), (640, 40), (245, 117, 16), -1)
            cv2.putText(image, ' '.join(sentence), (3,30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
            
            # Show to screen
            cv2.imshow('OpenCV Feed', image)

            # Break gracefully
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break
        cap.release()
        cv2.destroyAllWindows()
