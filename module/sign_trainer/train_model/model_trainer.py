import os
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split

def preprocess_data_and_create_labels(landmarks_file_path, sign_dict, sequence_length):
    sequences, labels = [], []

    # Load sequences
    for label_id, sign in sign_dict.items():  # Iterate over key-value pairs
        sign_path = os.path.join(landmarks_file_path, sign)  # Use value for path
        if not os.path.exists(sign_path):
            continue 

        try:
            sequences_in_path = sorted(int(seq) for seq in os.listdir(sign_path))
        except ValueError:
            print(f"Warning: Non-numeric sequence folder detected in {sign_path}")
            continue

        # for sequence in np.array(os.listdir(sign_path)).astype(int):
        for sequence in sequences_in_path:
            window = []
            for frame_num in range(sequence_length):
                frame_path = os.path.join(sign_path, str(sequence), f"{frame_num}.npy")
                window.append(np.load(frame_path))

            if len(window) == sequence_length:
                sequences.append(window)
                labels.append(label_id)

    X = np.array(sequences)
    y = tf.keras.utils.to_categorical(labels, num_classes=len(sign_dict)).astype(int) 
    return X, y

def create_model(input_shape, num_classes):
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
    noise = noise_factor * np.random.normal(size=data.shape)
    return data + noise


def train_model(checkpoint_path ,model_file_path, landmarks_file_path, sign_dict, sequence_length=30):
    # Preprocess Data
    X, y = preprocess_data_and_create_labels(landmarks_file_path, sign_dict, sequence_length)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=True, stratify= y, random_state=42)

    # Data Augmentation
    X_train_noisy = add_noise(X_train)

    # Create Model
    input_shape = (X_train.shape[1], X_train.shape[2])
    model = create_model(input_shape, num_classes=len(sign_dict))
    model.summary()

    checkpoint_callback = tf.keras.callbacks.ModelCheckpoint(
        filepath=os.path.join(checkpoint_path),  # Save the best model to a specified file
        monitor='val_loss',  # Monitor validation loss
        save_best_only=True,  # Save only when val_loss improves
        mode='min',  # Mode to check for improvement
        save_weights_only=False,  # Save the entire model (not just weights)
        verbose=1  # Print message when saving model
    )

    # Early Stopping
    early_stopping_callback = tf.keras.callbacks.EarlyStopping(
        patience=5,
        min_delta=0.001,
        restore_best_weights=True,
        verbose=0
    )

    # Train Model
    history = model.fit(
        X_train_noisy, y_train,
        validation_data=(X_test, y_test),
        epochs=200,
        batch_size=32,
        callbacks=[checkpoint_callback, early_stopping_callback]
    )

    # Evaluate on Test Data
    test_loss, test_accuracy = model.evaluate(X_test, y_test, verbose=0)
    print(f"Test Loss: {test_loss:.2f}, Test Accuracy: {test_accuracy * 100:.2f}")
    model.save(model_file_path)

    return model, history