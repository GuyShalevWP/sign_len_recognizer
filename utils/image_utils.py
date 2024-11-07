"""
Maneges the images load and display
"""
import cv2
import os

def load_example_image(sign, example_image_path='media/sign_lan/en/images', size=(100, 100)):
    """
    Loads and resizes an example image for the given label.

    :param label: The label of the example image to load.
    :param example_image_path: Path to the folder containing example images.
    :param size: Size to resize the example image (default is 100x100).
    :return: Resized example image or None if not found.
    """
    example_image_file = os.path.join(example_image_path, f"{sign.lower()}.png")
    example_image = cv2.imread(example_image_file)
    if example_image is not None:
        example_image = cv2.resize(example_image, size)
    return example_image

def overlay_example_sign(frame, example_image):
    """
    Overlays an example image onto the frame at the bottom-left corner with a 20-pixel offset 
    from the left edge and the bottom edge if the example image is not None.

    :param frame: The frame on which to overlay the image.
    :param example_image: The example image to overlay.
    """
    if example_image is None:
        return  # Do nothing if the example image is not loaded

    # Get dimensions of frame and overlay
    frame_height = frame.shape[0]
    overlay_height, overlay_width = example_image.shape[:2]

    # Position overlay 20 pixels from the left and 20 pixels above the bottom
    x = 20
    y = frame_height - overlay_height - 20

    # Ensure overlay fits within frame bounds
    if x + overlay_width <= frame.shape[1] and y >= 0:
        frame[y:y+overlay_height, x:x+overlay_width] = example_image



