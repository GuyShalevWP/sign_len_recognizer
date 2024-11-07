"""
Maneges the necessary initializes in the program
"""
import pickle
from pathlib import Path

def initialize_labels(labels_dir='./dict/labels_eng.pkl'):
    """
    Initializes labels by loading them from a pickle file or creating predefined labels if the file does not exist.

    :param labels_dir: Path to the pickle file where labels are stored.
    :return: Dictionary of labels.
    """
    # Define predefined labels with mixed data types for values (numbers as integers, letters as strings)
    predefined_labels = {i: str(i) for i in range(11)}  # Numbers 0-10 as {0: "0", 1: "1", ...}
    predefined_labels.update({i + 11: chr(65 + i) for i in range(26)})  # Letters A-Z as {11: "A", 12: "B", ...}
    predefined_labels[9999] = "BLANK"  # Blank label as {9999: "BLANK"}

    labels_path = Path(labels_dir)

    # If the pickle file exists, load existing labels from it; otherwise, initialize with predefined labels
    if labels_path.is_file():
        with open(labels_dir, 'rb') as f:
            labels = pickle.load(f)
    else:
        labels = predefined_labels
        # Save predefined labels to the pickle file for future use
        with open(labels_dir, 'wb') as f:
            pickle.dump(labels, f)

    return labels
