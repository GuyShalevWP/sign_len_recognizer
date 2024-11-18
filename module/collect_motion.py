import cv2
import time
from pathlib import Path

def capture_sign_video(label_index: int) -> None:
    """
    Captures video from the webcam with a countdown, then records and saves it as an MP4 file.
    """

    # Configuration parameters
    num_videos = 3
    duration = 2  # Duration of the video capture in seconds
    video_dir = Path('./data/media')
    output_dir = video_dir / str(label_index)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Open the webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    for video_num in range(1, num_videos + 1):
        filename = output_dir / f"{label_index}_{video_num}.mp4"

        # Set up VideoWriter for saving the video
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # 'mp4v' for MP4 format
        fps = 30.0  # Frames per second
        frame_size = (640, 480)  # Frame size (width, height)
        out = cv2.VideoWriter(str(filename), fourcc, fps, frame_size)

        print(f"Preparing to capture video {video_num}/{num_videos} for label {label_index}...")

        # Initial preview loop before recording
        window_name = "Recording"
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error: Failed to capture frame from webcam.")
                break

            cv2.putText(frame, "Press Space to start", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.imshow(window_name, frame)

            # Wait for space key press to start countdown
            if cv2.waitKey(1) & 0xFF == ord(' '):

                # Countdown loop
                for i in range(3, 0, -1):
                    start_time = time.time()
                    while time.time() - start_time < 1:
                        ret, frame = cap.read()
                        if not ret:
                            print("Error: Failed to capture frame from webcam.")
                            break
                        cv2.putText(frame, f"Starting in {i}", (200, 250), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
                        cv2.imshow(window_name, frame)
                        cv2.waitKey(1)
                break

        # Recording loop after countdown
        start_time = time.time()
        print(f"Recording video {video_num}/{num_videos} for {duration} seconds. Press 'q' to stop early.")

        while time.time() - start_time < duration:
            ret, frame = cap.read()
            if not ret:
                print("Error: Failed to capture frame from webcam.")
                break

            # Write each frame to the output video file
            out.write(frame)
            cv2.imshow(window_name, frame)

            # Stop recording if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        out.release()
        print(f"Video {video_num}/{num_videos} saved to {filename}")

        # Check if this was the last video
        if video_num < num_videos:
            print("Let's do it again. Press 'Space' when ready.")

    # Release resources and close windows
    cap.release()
    cv2.destroyAllWindows()
    print("All videos captured.")
