from module.sign_recognition import SignLanguageRecognizer
import cv2

class SignTranslator(SignLanguageRecognizer):
    def process_frame(self, frame):
        """
        Processes a single video frame to detect hand landmarks and display the predicted character as a subtitle.
        """
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)
        subtitle_text = ""

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                data_aux, x_, y_ = [], [], []

                for lm in hand_landmarks.landmark:
                    x_.append(lm.x)
                    y_.append(lm.y)

                for lm in hand_landmarks.landmark:
                    data_aux.append(lm.x - min(x_))
                    data_aux.append(lm.y - min(y_))

                # Make prediction
                predicted_character = self.predict(data_aux)
                if predicted_character:
                    subtitle_text = predicted_character  # Set the subtitle if prediction is made

        # Only add the subtitle if there's a recognized character
        if subtitle_text:
            frame = self.add_subtitle(frame, subtitle_text)

        return frame

    def add_subtitle(self, frame, text):
        """
        Adds a subtitle at the bottom center of the frame with the predicted character.
        """
        H, W, _ = frame.shape
        subtitle_height = 50
        overlay = frame.copy()

        # Get the size of the text to center it
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)[0]
        text_x = (W - text_size[0]) // 2  # Center text horizontally
        subtitle_x1 = text_x - 10  # Left edge of the rectangle
        subtitle_x2 = text_x + text_size[0] + 10  # Right edge of the rectangle
        subtitle_y1 = H - subtitle_height  # Top edge of the rectangle
        subtitle_y2 = H  # Bottom edge of the rectangle

        # Define and draw the centered subtitle background
        cv2.rectangle(overlay, (subtitle_x1, subtitle_y1), (subtitle_x2, subtitle_y2), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)

        # Display the text centered on the black background
        cv2.putText(
            frame, text, (text_x, H - 15), cv2.FONT_HERSHEY_SIMPLEX,
            1, (255, 255, 255), 2, cv2.LINE_AA
        )
        return frame


    def start_translation(self):
        self.start_recognition()  # Call inherited method
