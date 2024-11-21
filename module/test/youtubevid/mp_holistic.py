import os
import cv2
import numpy as np
import mediapipe as mp
from sklearn.model_selection import train_test_split
import tensorflow as tf
from sklearn.metrics import multilabel_confusion_matrix, accuracy_score
from scipy import stats

# Mediapipe models and utilities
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


def setup_data_folders(actions, data_path, no_sequences, sequence_length, start_folder):
    """Create data folders for storing keypoints."""
    for action in actions:
        dir_path = os.path.join(data_path, action)
        os.makedirs(dir_path, exist_ok=True)
        dir_max = np.max(np.array(os.listdir(dir_path)).astype(int)) if os.listdir(dir_path) else 0
        for sequence in range(1, no_sequences + 1):
            try:
                os.makedirs(os.path.join(dir_path, str(dir_max + sequence)))
            except FileExistsError:
                pass


def collect_keypoints(actions, data_path, no_sequences, sequence_length):
    """Collect keypoint data for each action."""
    cap = cv2.VideoCapture(0)
    with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
        for action in actions:
            for sequence in range(no_sequences):
                for frame_num in range(sequence_length):
                    ret, frame = cap.read()
                    if not ret:
                        break
                    image, results = mediapipe_detection(frame, holistic)
                    draw_styled_landmarks(image, results)

                    keypoints = extract_keypoints(results)
                    print(keypoints)
                    np.save(os.path.join(data_path, action, str(sequence), str(frame_num)), keypoints)

                    if frame_num == 0:
                        cv2.putText(image, f"STARTING {action} {sequence}", (120, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    cv2.imshow('OpenCV Feed', image)

                    if cv2.waitKey(10) & 0xFF == ord('q'):
                        cap.release()
                        cv2.destroyAllWindows()
                        return
    cap.release()
    cv2.destroyAllWindows()


to_categorical = tf.keras.utils.to_categorical
Sequential = tf.keras.models.Sequential
LSTM = tf.keras.layers.LSTM
Dense = tf.keras.layers.Dense
TensorBoard = tf.keras.callbacks.TensorBoard

# Function to build an LSTM model
def build_model(input_shape, actions):
    """Build an LSTM neural network model."""
    model = tf.keras.models.Sequential([
        tf.keras.layers.LSTM(64, return_sequences=True, activation='relu', input_shape=input_shape),
        tf.keras.layers.LSTM(128, return_sequences=True, activation='relu'),
        tf.keras.layers.LSTM(64, return_sequences=False, activation='relu'),
        tf.keras.layers.Dense(64, activation='relu'),
        tf.keras.layers.Dense(32, activation='relu'),
        tf.keras.layers.Dense(len(actions), activation='softmax')
    ])
    model.compile(optimizer='Adam', loss='categorical_crossentropy', metrics=['categorical_accuracy'])
    return model

def train_model(X_train, y_train, input_shape, actions):
    """Train the LSTM model and save it."""
    model = build_model(input_shape, actions)
    log_dir = os.path.join('Logs')
    tb_callback = TensorBoard(log_dir=log_dir)

    model.fit(X_train, y_train, epochs=2000, callbacks=[tb_callback])
    model.save('action.h5')
    return model

def main():
    """Main function to organize the workflow."""
    # Configuration
    actions = np.array(['hello', 'thanks', 'iloveyou'])
    no_sequences = 30
    sequence_length = 30
    start_folder = 30
    data_path = os.path.join('MP_Data')
    input_shape = (sequence_length, 1662)

    setup_data_folders(actions, data_path, no_sequences, sequence_length, start_folder)
    collect_keypoints(actions, data_path, no_sequences, sequence_length)

    sequences, labels = [], []
    label_map = {label: num for num, label in enumerate(actions)}
    for action in actions:
        for sequence in np.array(os.listdir(os.path.join(data_path, action))).astype(int):
            window = [np.load(os.path.join(data_path, action, str(sequence), f"{frame_num}.npy")) for frame_num in range(sequence_length)]
            sequences.append(window)
            labels.append(label_map[action])

    X = np.array(sequences)
    y = to_categorical(labels).astype(int)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.05)

    model = build_model(input_shape, actions)
    log_dir = os.path.join('Logs')
    tb_callback = TensorBoard(log_dir=log_dir)
    model.fit(X_train, y_train, epochs=2000, callbacks=[tb_callback])
    model.save('action.h5')

    yhat = model.predict(X_test)
    ytrue = np.argmax(y_test, axis=1).tolist()
    yhat = np.argmax(yhat, axis=1).tolist()
    print(multilabel_confusion_matrix(ytrue, yhat))
    print(accuracy_score(ytrue, yhat))


if __name__ == "__main__":
    main()
