import os
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split
from utils.logging_utils import setup_logger

logger = setup_logger(__name__)

def preprocess_data_and_create_labels(landmarks_file_path, sign_dict, sequence_length):
    """
    Preprocess data by loading sequences and their corresponding labels.

    Parameters
    ----------
    landmarks_file_path : str
        Path to the directory containing landmarks data.
    sign_dict : dict
        A dictionary mapping label IDs to sign names.
    sequence_length : int
        The length of each sequence (number of frames per sign).

    Returns
    -------
    X : numpy.ndarray
        The array of shape (num_samples, sequence_length, keypoints_dim).
    y : numpy.ndarray
        The one-hot encoded labels corresponding to each sequence.

    Notes
    -----
    If a sign directory doesn't exist or contains non-numeric folders, 
    that sign is skipped (with a warning logged).
    """
    sequences, labels = [], []

    for label_id, sign in sign_dict.items():
        sign_path = os.path.join(landmarks_file_path, sign)
        if not os.path.exists(sign_path):
            logger.warning(f"Sign path not found: {sign_path}. Skipping this sign.")
            continue

        try:
            sequences_in_path = sorted(int(seq) for seq in os.listdir(sign_path) if seq.isdigit())
        except ValueError:
            logger.warning(f"Non-numeric sequence folder detected in {sign_path}. Skipping.")
            continue

        for sequence in sequences_in_path:
            window = []
            for frame_num in range(sequence_length):
                frame_path = os.path.join(sign_path, str(sequence), f"{frame_num}.npy")
                if not os.path.exists(frame_path):
                    logger.warning(f"Frame {frame_path} not found. Skipping this sequence.")
                    window = []
                    break
                window.append(np.load(frame_path))

            if len(window) == sequence_length:
                sequences.append(window)
                labels.append(label_id)

    X = np.array(sequences)
    y = tf.keras.utils.to_categorical(labels, num_classes=len(sign_dict)).astype(int)
    return X, y

def create_model(input_shape, num_classes):
    """
    Create and compile the LSTM-based model for sign recognition.

    Parameters
    ----------
    input_shape : tuple
        The shape of the input data (sequence_length, keypoints_dim).
    num_classes : int
        The number of classes (signs) to predict.

    Returns
    -------
    model : tf.keras.Model
        The compiled Keras model.
    """
    model = tf.keras.models.Sequential([
        tf.keras.layers.Input(shape=input_shape),
        tf.keras.layers.Bidirectional(tf.keras.layers.LSTM(64, return_sequences=True, activation='relu')),
        tf.keras.layers.Bidirectional(tf.keras.layers.LSTM(128, return_sequences=True, activation='relu')),
        tf.keras.layers.Bidirectional(tf.keras.layers.LSTM(64, activation='relu')),
        tf.keras.layers.BatchNormalization(),
        tf.keras.layers.Dense(64, activation='relu'),
        tf.keras.layers.Dense(32, activation='relu'),
        tf.keras.layers.Dense(num_classes, activation='softmax')
    ])
    optimizer = tf.keras.optimizers.Adam(learning_rate=0.0001, clipvalue=1.0)
    model.compile(
        optimizer=optimizer, 
        loss='categorical_crossentropy', 
        metrics=['accuracy']
    )
    return model

def add_noise(data, noise_factor=0.05):
    """
    Add Gaussian noise to the data for augmentation.

    Parameters
    ----------
    data : numpy.ndarray
        The input data array to add noise to.
    noise_factor : float
        The factor controlling noise amplitude.

    Returns
    -------
    numpy.ndarray
        The noisy data array.
    """
    noise = noise_factor * np.random.normal(size=data.shape)
    return data + noise

def train_model(checkpoint_path, model_file_path, landmarks_file_path, sign_dict, sequence_length=30):
    """
    Train the model using the provided dataset, sign dictionary, and configuration.

    Parameters
    ----------
    checkpoint_path : str
        The path to save the model checkpoints.
    model_file_path : str
        The path to save the trained model.
    landmarks_file_path : str
        The path to the directory containing landmark data.
    sign_dict : dict
        Dictionary mapping integer label IDs to sign names.
    sequence_length : int, optional
        The number of frames per sequence, by default 30.

    Returns
    -------
    model : tf.keras.Model
        The trained model.
    history : tf.keras.callbacks.History
        The training history object containing training stats.

    Notes
    -----
    The user will not see real-time training progress (verbose=0).
    Instead, a "please wait" message can be logged or displayed via other means.
    The results, including test loss and accuracy, are logged to logger.
    """
    logger.info("Preparing to train model, please wait...")

    # Preprocess Data
    X, y = preprocess_data_and_create_labels(landmarks_file_path, sign_dict, sequence_length)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=True, stratify=y, random_state=42)

    # Data Augmentation
    X_train_noisy = add_noise(X_train)

    # Create and summarize Model
    input_shape = (X_train.shape[1], X_train.shape[2])
    model = create_model(input_shape, num_classes=len(sign_dict))
    # No direct printing to user, logs only
    model.summary(print_fn=lambda x: logger.info(x)) 

    # Callbacks
    checkpoint_callback = tf.keras.callbacks.ModelCheckpoint(
        filepath=os.path.join(checkpoint_path),
        monitor='val_loss',
        save_best_only=True,
        mode='min',
        save_weights_only=False,
        verbose=0  # No stdout messages
    )

    early_stopping_callback = tf.keras.callbacks.EarlyStopping(
        patience=5,
        min_delta=0.001,
        restore_best_weights=True,
        verbose=0
    )

    # Train Model (no progress shown to user)
    history = model.fit(
        X_train_noisy, y_train,
        validation_data=(X_test, y_test),
        epochs=200,
        batch_size=32,
        callbacks=[checkpoint_callback, early_stopping_callback],
        verbose=0  # Disable training progress output
    )

    # Evaluate on Test Data
    test_loss, test_accuracy = model.evaluate(X_test, y_test, verbose=0)
    logger.info(f"Test Loss: {test_loss:.2f}, Test Accuracy: {test_accuracy * 100:.2f}%")

    # Save final model
    model.save(model_file_path)

    return model, history
