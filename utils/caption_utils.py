"""
Manages the loading, displaying, and cleaning of images.
"""
import shutil
import cv2
from pathlib import Path
import numpy as np

class CaptionManager:
    def __init__(self) -> None:
        """
        Initializes the CaptionManager with a path to the example images directory.
        """
        pass

    def load_example_image(self, sign: str, example_image_path: str) -> np.ndarray | None:
        """
        Loads and resizes an example image for the given label.

        :param sign: The label of the example image to load.
        :param example_image_path: Path to the folder containing example images.
        :return: Resized example image or None if not found.
        """
        example_image_path = Path(example_image_path)
        size = (150, 150)  # Size to resize the example image
        example_image_file = example_image_path / f"{sign.lower()}.png"
        example_image = cv2.imread(str(example_image_file))

        if example_image is None:  # If image is not found, return None
            return None
        
        return cv2.resize(example_image, size)

    def overlay_example_sign(self, frame: np.ndarray, example_image: np.ndarray | None) -> None:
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

    def delete_media_dir(self, media_dir: str) -> None:
        """
        Deletes all subdirectories and their contents within the specified image directory,
        leaving the main directory intact.

        :param media_dir: The path to the main directory containing the subdirectories to delete.
        """
        image_dir_path = Path(media_dir)

        # Check if the directory exists
        if not image_dir_path.exists():
            print(f"Directory '{media_dir}' does not exist.")
            return

        # Loop through each subdirectory in the specified image directory
        for dir_ in image_dir_path.iterdir():
            if dir_.is_dir():
                shutil.rmtree(dir_)
                print(f"Deleted directory: {dir_}")
