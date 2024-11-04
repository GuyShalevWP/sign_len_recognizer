
# from module.preprocess_images import PreprocessImages
# from module.model_trainer import ModelTrainer
# from module.sign_trainer import SignTrainer

# def main():

#     # tarin = SignTrainer()
#     # tarin.add_sign()

#     # Initialize and extract landmarks, then save them for the model training step
#     create_dataset = PreprocessImages()
#     create_dataset.extract_landmarks()  # Run extraction

#     # Initialize model trainer and proceed with training
#     model_train = ModelTrainer() 
#     model_train.build_and_train()


# if __name__ == "__main__":
#     main()


import cv2
import mediapipe as mp
import numpy as np
import tensorflow as tf
from utils.initializers_util import initialize_labels  # Assuming this handles label decoding

# Load the trained model and label encoder
model = tf.keras.models.load_model('./model/sign_language_model.keras')  # Load the .keras model
labels_dict = initialize_labels('./dict/labels_eng.pkl')  # Load or initialize label dictionary

# Initialize video capture for webcam
cap = cv2.VideoCapture(0)  # Change to `1` or `2` if multiple webcams are connected

# Initialize MediaPipe Hands model for hand landmark detection
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles
hands = mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)

# Main loop to continuously capture and process frames from the webcam
while True:
    data_aux = []  # List to store normalized landmark positions for model input
    x_ = []  # List to store x-coordinates for bounding box
    y_ = []  # List to store y-coordinates for bounding box

    ret, frame = cap.read()  # Capture a frame from the webcam
    if not ret:
        print("Error: Could not capture image from webcam.")
        break

    H, W, _ = frame.shape  # Get frame dimensions
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # Convert frame to RGB for MediaPipe

    # Process frame with MediaPipe Hands model to detect landmarks
    results = hands.process(frame_rgb)
    if results.multi_hand_landmarks:
        # Draw hand landmarks on the frame for visualization
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(
                frame,  # Image to draw on
                hand_landmarks,  # Hand landmarks to draw
                mp_hands.HAND_CONNECTIONS,  # Connections to draw between landmarks
                mp_drawing_styles.get_default_hand_landmarks_style(),
                mp_drawing_styles.get_default_hand_connections_style()
            )

        # Extract and normalize hand landmarks
        for hand_landmarks in results.multi_hand_landmarks:
            for lm in hand_landmarks.landmark:
                x_.append(lm.x)  # Store x-coordinate
                y_.append(lm.y)  # Store y-coordinate

            # Normalize landmark positions relative to the hand's bounding box
            for lm in hand_landmarks.landmark:
                data_aux.append(lm.x - min(x_))
                data_aux.append(lm.y - min(y_))

        # Define the bounding box around the hand for visual feedback
        x1, y1 = int(min(x_) * W), int(min(y_) * H)
        x2, y2 = int(max(x_) * W), int(max(y_) * H)

        # Convert data_aux to a numpy array and make a prediction
        data_aux = np.array(data_aux).reshape(1, -1)  # Reshape to match model input
        prediction = model.predict(data_aux)
        predicted_index = np.argmax(prediction)  # Get the index of the highest confidence prediction

        # Decode the predicted label from labels_dict
        predicted_character = labels_dict.get(predicted_index, "Unknown")  # Safely get label, default to "Unknown"

        # Draw the bounding box and prediction text on the frame
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 0), 4)
        cv2.putText(
            frame, predicted_character, (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 3, cv2.LINE_AA
        )

    # Display the frame with annotations
    cv2.imshow('Sign Language Recognition', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break  # Exit loop if 'q' is pressed

# Release resources
cap.release()
cv2.destroyAllWindows()
