import cv2

def find_working_camera():
    """
    Tries to find a working camera by iterating through indices 0 to 5.
    Returns the VideoCapture object if a camera is found, or None if no camera is found.
    """
    for i in range(6):  # Check camera indices from 0 to 5
        cap = cv2.VideoCapture(i)
        if cap is not None and cap.isOpened():
            print(f"Camera found at index {i}")
            return cap
        cap.release()  # Release if it's not working

    print("Couldn't find any camera. Check if the camera is connected.")
    return None