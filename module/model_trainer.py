import pickle
import tensorflow as tf
from sklearn.model_selection import train_test_split
import numpy as np

from utils.initializers_util import initialize_labels

class ModelTrainer:
    def __init__(self, landmarks_path='./data/landmarks/eng/landmarks_setdata.pkl', labels_dir='./dict/eng/labels_eng.pkl'):
        """
        Initializes the ModelTrainer class for training, evaluating, and saving a model on the hand landmarks dataset.
        
        :param landmarks_path: Path to the .pickle file containing preprocessed landmarks and labels.
        :param labels_dir: Path to the pickle file for storing labels.
        """
        # Load or initialize the label map
        self.label_map = initialize_labels(labels_dir)

        # Load landmarks and labels dataset
        with open(landmarks_path, 'rb') as f:
            data_dict = pickle.load(f)
        self.data = np.array(data_dict['data'])
        self.labels = np.array(data_dict['labels'])

        self.num_classes = len(self.label_map)

        # Split data for training and testing
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            self.data, self.labels, test_size=0.2, shuffle=True, stratify=self.labels, random_state=42
        )

    def build_and_train(self, model_save_path='./model/eng/sign_language_model.keras', epochs=20):
        """
        Builds, trains, evaluates, and saves the model.

        :param model_save_path: Path to save the trained model.
        :param epochs: Number of training epochs.
        :return: Training history and evaluation results (loss and accuracy).
        """
        # Build model
        self.model = tf.keras.models.Sequential([
            tf.keras.layers.Input(shape=(self.data.shape[1],)),
            tf.keras.layers.Dense(128, activation='relu'),
            tf.keras.layers.Dense(64, activation='relu'),
            tf.keras.layers.Dense(self.num_classes, activation='softmax')
        ])
        self.model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])

        # Train model
        history = self.model.fit(self.X_train, self.y_train, epochs=epochs, validation_data=(self.X_test, self.y_test))

        # Evaluate model
        test_loss, test_accuracy = self.model.evaluate(self.X_test, self.y_test)
        print(f'Test Accuracy: {test_accuracy * 100:.2f}%')

        # Save model
        self.model.save(model_save_path)
        print(f"Model saved to {model_save_path}")

        return history, (test_loss, test_accuracy)
