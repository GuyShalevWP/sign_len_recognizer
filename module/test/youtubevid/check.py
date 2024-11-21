import os
import cv2
import numpy as np
import mediapipe as mp
from sklearn.model_selection import train_test_split
import tensorflow as tf
from sklearn.metrics import multilabel_confusion_matrix, accuracy_score
from scipy import stats

mp_holistic = mp.solutions.holistic
mp_drawing = mp.solutions.drawing_utils

def mediapipe_detection(image, model):
    """Perform mediapipe detection on an image."""
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB) # COLOR CONVERSION BGR 2 RGB
    image.flags.writeable = False # Image is no longer writeable
    results = model.process(image) # Make prediction
    image.flags.writeable = True # Image is now writeable  
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR) # COLOR COVERSION RGB 2 BGR
    return image, results

def draw_styled_landmarks(image, results):
    """Draw styled landmarks on an image."""
    styles = {
        "face": [(80, 110, 10), (80, 256, 121)],
        "pose": [(80, 22, 10), (80, 44, 121)],
        "left_hand": [(121, 22, 76), (121, 44, 250)],
        "right_hand": [(245, 117, 66), (245, 66, 230)],
    }

    mp_drawing.draw_landmarks(
        image, results.face_landmarks, mp_holistic.FACEMESH_TESSELATION,
        mp_drawing.DrawingSpec(color=styles["face"][0], thickness=1, circle_radius=1),
        mp_drawing.DrawingSpec(color=styles["face"][1], thickness=1, circle_radius=1)
    )
    mp_drawing.draw_landmarks(
        image, results.pose_landmarks, mp_holistic.POSE_CONNECTIONS,
        mp_drawing.DrawingSpec(color=styles["pose"][0], thickness=2, circle_radius=4),
        mp_drawing.DrawingSpec(color=styles["pose"][1], thickness=2, circle_radius=2)
    )
    mp_drawing.draw_landmarks(
        image, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
        mp_drawing.DrawingSpec(color=styles["left_hand"][0], thickness=2, circle_radius=4),
        mp_drawing.DrawingSpec(color=styles["left_hand"][1], thickness=2, circle_radius=2)
    )
    mp_drawing.draw_landmarks(
        image, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS,
        mp_drawing.DrawingSpec(color=styles["right_hand"][0], thickness=2, circle_radius=4),
        mp_drawing.DrawingSpec(color=styles["right_hand"][1], thickness=2, circle_radius=2)
    )

def extract_keypoints(results):
    """Extract keypoints from mediapipe results."""
    pose = np.array([[res.x, res.y, res.z, res.visibility] for res in results.pose_landmarks.landmark]).flatten() if results.pose_landmarks else np.zeros(33 * 4)
    face = np.array([[res.x, res.y, res.z] for res in results.face_landmarks.landmark]).flatten() if results.face_landmarks else np.zeros(468 * 3)
    lh = np.array([[res.x, res.y, res.z] for res in results.left_hand_landmarks.landmark]).flatten() if results.left_hand_landmarks else np.zeros(21 * 3)
    rh = np.array([[res.x, res.y, res.z] for res in results.right_hand_landmarks.landmark]).flatten() if results.right_hand_landmarks else np.zeros(21 * 3)
    return np.concatenate([pose, face, lh, rh])

def collect_keypoints():
    # Path for exported data, numpy arrays
    DATA_PATH = os.path.join('MP_Data')

    # Actions that we try to detect
    actions = np.array(['hello', 'thanks', 'iloveyou'])
    # Number of sequences per action
    num_sequences = 30
    # Frames per sequence
    sequence_length = 30
    # Starting folder index
    start_folder = 30

    # Ensure the main directory exists
    if not os.path.exists(DATA_PATH):
        os.makedirs(DATA_PATH)

    # Create folders for each action if not already present
    for action in actions:
        action_path = os.path.join(DATA_PATH, action)
        if not os.path.exists(action_path):
            os.makedirs(action_path)

        for sequence in range(start_folder, start_folder + num_sequences):
            sequence_path = os.path.join(action_path, str(sequence))
            if not os.path.exists(sequence_path):
                os.makedirs(sequence_path)

    # Open the webcam
    cap = cv2.VideoCapture(0)
    # Set up the Mediapipe model
    with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
        # Loop through actions
        for action in actions:
            # Loop through sequences
            for sequence in range(start_folder, start_folder + num_sequences):
                sequence_path = os.path.join(action_path, str(sequence))
                # Loop through frames in a sequence
                for frame_num in range(sequence_length):
                    # Capture a frame
                    ret, frame = cap.read()
                    if not ret:
                        print("Error: Unable to read frame from webcam.")
                        break

                    # Perform Mediapipe detection
                    image, results = mediapipe_detection(frame, holistic)

                    # Draw landmarks on the frame
                    draw_styled_landmarks(image, results)

                    # Display collection progress
                    if frame_num == 0:
                        cv2.putText(image, 'STARTING COLLECTION', (120, 200),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 4, cv2.LINE_AA)
                        cv2.putText(image, f'Collecting frames for {action} Video Number {sequence}', (15, 12),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
                        cv2.imshow('OpenCV Feed', image)
                        cv2.waitKey(500)
                    else:
                        cv2.putText(image, f'Collecting frames for {action} Video Number {sequence}', (15, 12),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
                        cv2.imshow('OpenCV Feed', image)

                    # Extract and save keypoints
                    keypoints = extract_keypoints(results)
                    npy_path = os.path.join(DATA_PATH, action, str(sequence), str(frame_num))
                    np.save(npy_path, keypoints)

                    # Break if 'q' is pressed
                    if cv2.waitKey(10) & 0xFF == ord('q'):
                        cap.release()
                        cv2.destroyAllWindows()
                        return

    # Release resources
    cap.release()
    cv2.destroyAllWindows()


def preprocess_data_and_create_labels(DATA_PATH, actions, sequence_length):
    # Label mapping
    label_map = {label: num for num, label in enumerate(actions)}
    sequences, labels = [], []

    # Load sequences
    for action in actions:
        action_path = os.path.join(DATA_PATH, action)
        for sequence in np.array(os.listdir(action_path)).astype(int):
            window = []
            for frame_num in range(sequence_length):
                frame_path = os.path.join(action_path, str(sequence), f"{frame_num}.npy")
                if not os.path.exists(frame_path):
                    print(f"Missing file: {frame_path}")
                    continue
                window.append(np.load(frame_path))
            if len(window) == sequence_length:
                sequences.append(window)
                labels.append(label_map[action])
    
    X = np.array(sequences)
    y = tf.keras.utils.to_categorical(labels).astype(int)
    return X, y


def create_lstm_model(input_shape, num_classes):
    model = tf.keras.models.Sequential([
        tf.keras.layers.Input(shape=input_shape),
        tf.keras.layers.LSTM(64, return_sequences=True, activation='relu'),
        tf.keras.layers.LSTM(128, return_sequences=True, activation='relu'),
        tf.keras.layers.LSTM(64, return_sequences=False, activation='relu'),
        tf.keras.layers.Dense(64, activation='relu'),
        tf.keras.layers.Dense(32, activation='relu'),
        tf.keras.layers.Dense(num_classes, activation='softmax')
    ])
    # optimizer = tf.keras.optimizers.Adam(learning_rate=0.0001)
    model.compile(optimizer='Adam', loss='categorical_crossentropy', metrics=['accuracy'])
    return model


def train_model(DATA_PATH, actions, sequence_length=30):
    
    # Preprocess Data
    X, y = preprocess_data_and_create_labels(DATA_PATH, actions, sequence_length)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1, random_state=42)

    # Create Model
    input_shape = (X.shape[1], X.shape[2])
    model = create_lstm_model(input_shape, len(actions))

    # Callbacks
    model_checkpoint = tf.keras.callbacks.ModelCheckpoint('model.keras', monitor='val_loss', save_best_only=True)

    # Train Model
    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=200,
        batch_size=32,
        callbacks=[model_checkpoint]
    )

    # Evaluate on Test Data
    model = tf.keras.models.load_model('model.keras')
    test_loss, test_accuracy = model.evaluate(X_test, y_test)
    print(f"Test Loss: {test_loss:.2f}, Test Accuracy: {test_accuracy * 100:.2f}")

    return model, history



def prob_viz(res, actions, input_frame):
    colors = [(245,117,16), (117,245,16), (16,117,245)]
    output_frame = input_frame.copy()
    for num, prob in enumerate(res):
        cv2.rectangle(output_frame, (0,60+num*40), (int(prob*100), 90+num*40), colors[num], -1)
        cv2.putText(output_frame, actions[num], (0, 85+num*40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2, cv2.LINE_AA)
        
    return output_frame

def test_in_real_time(actions):
    model = tf.keras.models.load_model('model.keras')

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
            image, results = mediapipe_detection(frame, holistic)
            draw_styled_landmarks(image, results)
            
            # Extract keypoints and make predictions
            keypoints = extract_keypoints(results)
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


def main():
    # Collect keyponts
    # collect_keypoints()
    # Train model
    # DATA_PATH = 'MP_Data'
    actions = np.array(['hello', 'thanks', 'iloveyou'])
    # train_model(DATA_PATH, actions)

    test_in_real_time(actions)

if __name__ == "__main__":
    main()