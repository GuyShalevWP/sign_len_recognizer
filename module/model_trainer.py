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

        for sequence in np.array(os.listdir(sign_path)).astype(int):
            window = []
            for frame_num in range(sequence_length):
                frame_path = os.path.join(sign_path, str(sequence), f"{frame_num}.npy")
                window.append(np.load(frame_path))

            if len(window) == sequence_length:
                sequences.append(window)
                labels.append(label_id)

    X = np.array(sequences)
    y = tf.keras.utils.to_categorical(labels, num_classes=len(sign_dict)).astype(int)  # One-hot encode
    return X, y

def create_lstm_model(input_shape, num_classes):
    model = tf.keras.models.Sequential([
        tf.keras.layers.Input(shape=input_shape),
        tf.keras.layers.LSTM(64, return_sequences=True, activation='relu'),
        tf.keras.layers.LSTM(128, return_sequences=True, activation='relu'),
        tf.keras.layers.LSTM(64, return_sequences=False, activation='relu'),
        tf.keras.layers.BatchNormalization(),
        tf.keras.layers.Dense(64, activation='relu'),
        tf.keras.layers.Dropout(0.3),
        tf.keras.layers.Dense(32, activation='relu'),
        tf.keras.layers.Dropout(0.3),
        tf.keras.layers.Dense(num_classes, activation='softmax')
    ])
    optimizer = tf.keras.optimizers.Adam(learning_rate=0.0001)
    model.compile(optimizer=optimizer, loss='categorical_crossentropy', metrics=['accuracy'])
    # model.compile(optimizer='Adam', loss='categorical_crossentropy', metrics=['accuracy'])
    model.summary()
    return model


def train_model(landmarks_file_path, sign_dict, sequence_length=30):
    # Preprocess Data |  shuffle=True, stratify=y,
    X, y = preprocess_data_and_create_labels(landmarks_file_path, sign_dict, sequence_length)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=True, stratify= y, random_state=42)

    # Create Model
    input_shape = (X_train.shape[1], X_train.shape[2])
    model = create_lstm_model(input_shape, len(sign_dict))

    # Train Model
    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=200,
        batch_size=32,
        callbacks=[tf.keras.callbacks.EarlyStopping(patience=5, min_delta=0.001)]
    )

    # Evaluate on Test Data
    test_loss, test_accuracy = model.evaluate(X_test, y_test)
    print(f"Test Loss: {test_loss:.2f}, Test Accuracy: {test_accuracy * 100:.2f}")
    model.save('model\eng\sign_language.keras')

    return model, history