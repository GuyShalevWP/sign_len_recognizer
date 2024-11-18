import h5py
import tensorflow as tf
from sklearn.model_selection import train_test_split
import numpy as np

class ModelTrainer:
    def __init__(self, landmarks_file_path: str, labels_dict: dict[int, str]) -> None:
        """
        Initializes the ModelTrainer class for training, evaluating, and saving a model on the hand landmarks dataset.
        
        :param landmarks_file_path: Path to the .h5 file containing preprocessed landmarks and labels.
        :param labels_dict: Dictionary mapping class indices to class names.
        """
        # Load or initialize the label map
        self.label_map = labels_dict

        # Load landmarks and labels dataset from HDF5
        with h5py.File(landmarks_file_path, 'r') as h5f:
            self.data = np.array(h5f['data'])  # Shape: (num_samples, num_frames, num_features)
            self.labels = np.array(h5f['labels'])  # Shape: (num_samples,)

        self.num_classes = len(self.label_map)

        # Split data for training and testing
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            self.data, self.labels, test_size=0.2, shuffle=True, stratify=self.labels, random_state=42
        )

    def build_and_train(self, model_file_path: str):
        """
        Builds, trains, evaluates, and saves the model.

        :param model_file_path: Path to save the trained model.
        :return: Training history and evaluation results (loss and accuracy).
        """
        # Build model
        # self.model = tf.keras.models.Sequential([
        #     tf.keras.layers.Input(shape=(self.X_train.shape[1], self.X_train.shape[2])),  # (num_frames, num_features)
        #     tf.keras.layers.LSTM(128, return_sequences=True),  # LSTM layer for temporal patterns
        #     tf.keras.layers.LSTM(64),  # Another LSTM layer for summarizing sequences
        #     tf.keras.layers.Dense(64, activation='relu'),  # Fully connected layer
        #     tf.keras.layers.Dense(self.num_classes, activation='softmax')  # Output layer
        # ])
        # self.model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])

        self.model = tf.keras.models.Sequential([
            tf.keras.layers.Input(shape=(self.X_train.shape[1], self.X_train.shape[2])),  # (num_frames, num_features)
            tf.keras.layers.Bidirectional(tf.keras.layers.LSTM(128, return_sequences=True)),  # Bidirectional LSTM
            tf.keras.layers.Dropout(0.3),  # Dropout for regularization
            tf.keras.layers.LSTM(64),  # LSTM layer
            tf.keras.layers.Dense(128, activation='relu', kernel_regularizer=tf.keras.regularizers.l2(0.01)),  # Dense with L2
            tf.keras.layers.Dropout(0.3),  # Dropout
            tf.keras.layers.Dense(self.num_classes, activation='softmax')  # Output layer
        ])
        # self.model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001), loss='sparse_categorical_crossentropy', metrics=['accuracy'])
        self.model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])

        # Train model
        history = self.model.fit(
            self.X_train, self.y_train,
            validation_data=(self.X_test, self.y_test),
            epochs=50,
            batch_size=32
        )

        # Evaluate model
        test_loss, test_accuracy = self.model.evaluate(self.X_test, self.y_test)
        print(f'Test Accuracy: {test_accuracy * 100:.2f}%')

        # Save model
        self.model.save(model_file_path)
        print(f"Model saved to {model_file_path}")

        return history, (test_loss, test_accuracy)
