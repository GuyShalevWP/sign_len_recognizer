import pickle  # To load the pre-trained model from a pickle file
import cv2  # OpenCV for video capturing and image processing
import mediapipe as mp  # Mediapipe for hand landmark detection
import numpy as np  # NumPy for data manipulation

import warnings
warnings.filterwarnings("ignore")

# Load the pre-trained model and dataset from the pickle files
model_dict = pickle.load(open('./model.p', 'rb'))
model = model_dict['model']  # Extract the model from the dictionary
dataset = pickle.load(open('./data.pickle', 'rb'))  # Load the dataset

# Initialize video capture from the webcam (camera index 0)
cap = cv2.VideoCapture(0)

# Initialize Mediapipe Hand Detection
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils  # For drawing hand landmarks
mp_drawing_styles = mp.solutions.drawing_styles  # For drawing styles

# Set up the hands object with static image mode and a minimum detection confidence
hands = mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)

# Dictionary for converting model output to corresponding gesture/character labels
labels_dict = {0: 'A', 1: 'B', 2: 'G', 3: 'L', 4: 'V'}

# Reverse the labels_dict to map characters back to their numerical labels
reverse_labels_dict = {v: str(k) for k, v in labels_dict.items()}

# Function to check if the real-time hand data matches the stored training data with a tolerance
def is_similar(current_hand_data, predicted_character, dataset, tolerance=0.2):
    # Convert the predicted character back to its numerical label
    predicted_label = reverse_labels_dict.get(predicted_character)

    # Find all samples in the dataset with the predicted label
    matching_data = [dataset['data'][i] for i, label in enumerate(dataset['labels']) if label == predicted_label]
    
    # If no matching data is found, print a message and return False
    if len(matching_data) == 0:
        # print("No matching data found for this label!")
        return False

    # Check if the current hand data is within the tolerance of any of the stored landmarks
    match_found = False
    for stored_hand_data in matching_data:
        dist = np.linalg.norm(np.array(current_hand_data) - np.array(stored_hand_data))
        if dist < tolerance:
            match_found = True
    
    return match_found

# Main loop to capture video frames and make predictions in real-time
while True:

    # Prepare containers for landmark coordinates (x and y) for each hand
    data_aux = []
    x_ = []
    y_ = []

    # Capture a frame from the webcam
    ret, frame = cap.read()

    # Get frame dimensions (Height, Width, Channels)
    H, W, _ = frame.shape

    # Convert the frame from BGR (OpenCV format) to RGB (Mediapipe format)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Process the frame to detect hand landmarks
    results = hands.process(frame_rgb)

    # If hand landmarks are detected
    if results.multi_hand_landmarks:
        hand_predictions = []  # To store predictions for each hand
        
        # Loop through each detected hand
        for hand_landmarks in results.multi_hand_landmarks:
            hand_data_aux = []  # Store data for individual hands
            x_hand = []  # Store x coordinates for each hand
            y_hand = []  # Store y coordinates for each hand
            
            # Draw landmarks and connections on the hand
            mp_drawing.draw_landmarks(
                frame,  # The image to draw on (the original frame)
                hand_landmarks,  # The detected hand landmarks
                mp_hands.HAND_CONNECTIONS,  # Connections between landmarks
                mp_drawing_styles.get_default_hand_landmarks_style(),  # Styling for landmarks
                mp_drawing_styles.get_default_hand_connections_style())  # Styling for connections

            # Extract landmark coordinates for the current hand
            for i in range(len(hand_landmarks.landmark)):
                # Get the normalized x, y coordinates of each landmark
                x = hand_landmarks.landmark[i].x
                y = hand_landmarks.landmark[i].y

                x_hand.append(x)
                y_hand.append(y)

            # Normalize the landmarks by subtracting the minimum x and y values
            for i in range(len(hand_landmarks.landmark)):
                x = hand_landmarks.landmark[i].x
                y = hand_landmarks.landmark[i].y
                hand_data_aux.append(x - min(x_hand))  # Normalize x-coordinate
                hand_data_aux.append(y - min(y_hand))  # Normalize y-coordinate

            # Store the data for each hand
            data_aux.append(hand_data_aux)

        # For each hand detected, make predictions
        for hand_data in data_aux:
            if len(hand_data) == 42:  # Ensure the hand data matches expected input size
                prediction = model.predict([np.asarray(hand_data)])
                predicted_character = labels_dict[int(prediction[0])]

                # Check if the current hand data is within tolerance for the predicted label
                if is_similar(hand_data, predicted_character, dataset):
                    hand_predictions.append(predicted_character)

        # print(predicted_character)
        # print(hand_predictions)
        # print(is_similar(hand_data, predicted_character, dataset))
        
        # Get the bounding box for the hand using the min and max of x_ and y_
        x1 = int(min(x_hand) * W)  # Convert normalized coordinates to pixel coordinates
        y1 = int(min(y_hand) * H)
        x2 = int(max(x_hand) * W)
        y2 = int(max(y_hand) * H)

        # Draw bounding box and display prediction for each detected hand if it passed the similarity check
        for predicted_character in hand_predictions:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 0), 4)
            cv2.putText(frame, predicted_character, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 3,
                        cv2.LINE_AA)

    # Show the frame with the drawn landmarks, bounding box, and prediction
    cv2.imshow('frame', frame)

    # Wait for 1ms and break the loop if a key is pressed
    cv2.waitKey(1)

# Release the webcam and close any open windows when the loop ends
cap.release()
cv2.destroyAllWindows()
