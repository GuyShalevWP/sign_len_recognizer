import cv2
import time
from datetime import datetime
from module.sign_recognition import SignLanguageRecognizer
from utils.history_log_utils import log_sign, save_log

class SignTranslator(SignLanguageRecognizer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Record the start time of the app to calculate elapsed time
        self.start_time = time.time()
        
        # Initialize an empty list to store log entries
        self.log_entries = []
        
        # Format the current date for the log file name
        self.date_str = datetime.now().strftime('%m-%d-%Y')
        
        # Path to the log file where history will be saved on exit
        self.log_file_path = f"history_log_{self.date_str}.txt"
        
        # Track the last logged sign to avoid duplicate entries
        self.last_logged_sign = None

    def process_frame(self, frame):
        """
        Processes a single video frame to detect hand landmarks and display 
        the predicted character as a subtitle only if it changes.
        """
        # Convert the frame to RGB for processing with MediaPipe
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame to detect hand landmarks
        results = self.hands.process(frame_rgb)
        
        # Initialize an empty subtitle text
        subtitle_text = ""

        # Check if any hand landmarks were detected
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Prepare lists to store the normalized landmark coordinates
                data_aux, x_, y_ = [], [], []

                # Extract and store the x and y coordinates of each landmark
                for lm in hand_landmarks.landmark:
                    x_.append(lm.x)
                    y_.append(lm.y)

                # Normalize the coordinates relative to the minimum x and y values
                for lm in hand_landmarks.landmark:
                    data_aux.append(lm.x - min(x_))
                    data_aux.append(lm.y - min(y_))

                # Make a prediction for the current hand
                predicted_character = self.predict(data_aux)
                
                # If a character is recognized, update the subtitle text
                if predicted_character:
                    subtitle_text = predicted_character
                    # Log the recognized sign only if it has changed
                    self.last_logged_sign = log_sign(
                        sign_text=subtitle_text, 
                        last_logged_sign=self.last_logged_sign, 
                        start_time=self.start_time, 
                        log_entries=self.log_entries
                    )

        # Only add the subtitle to the frame if there is a recognized character
        if subtitle_text:
            frame = self.add_subtitle(frame, subtitle_text)
        return frame

    def add_subtitle(self, frame, text):
        """
        Adds a subtitle with the recognized sign at the bottom center of the frame.
        """
        # Get frame dimensions
        H, W, _ = frame.shape
        subtitle_height = 50
        overlay = frame.copy()

        # Get the text size to center it horizontally
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)[0]
        
        # Calculate the x-coordinate for centering the subtitle background and text
        text_x = (W - text_size[0]) // 2
        subtitle_x1 = text_x - 10  # Left edge of the background rectangle
        subtitle_x2 = text_x + text_size[0] + 10  # Right edge of the background rectangle
        subtitle_y1 = H - subtitle_height  # Top edge of the background rectangle
        subtitle_y2 = H  # Bottom edge of the background rectangle

        # Draw a semi-transparent black rectangle as the subtitle background
        cv2.rectangle(overlay, (subtitle_x1, subtitle_y1), (subtitle_x2, subtitle_y2), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)

        # Display the text in white, centered on the background rectangle
        cv2.putText(
            frame, text, (text_x, H - 15), cv2.FONT_HERSHEY_SIMPLEX,
            1, (255, 255, 255), 2, cv2.LINE_AA
        )
        return frame

    def start_translation(self):
        """
        Starts the real-time translation process and saves the log on exit.
        """
        try:
            # Begin the sign recognition process
            self.start_recognition()  
        except KeyboardInterrupt:
            # Handle a keyboard interrupt (e.g., Ctrl+C) gracefully
            print("\nApplication interrupted by user.")
        finally:
            # Ensure the log is saved on exit, regardless of how the app closes
            save_log(self.log_entries, self.log_file_path, self.date_str)
            # Release resources and close all windows
            self.cap.release()
            cv2.destroyAllWindows()
