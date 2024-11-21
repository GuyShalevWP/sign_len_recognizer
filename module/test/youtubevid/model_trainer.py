import os
import shutil
import numpy as np
import tensorflow as tf
from scipy.spatial.distance import cosine
import numpy as np

# Define actions and paths
actions = ['hello', 'thanks', 'iloveyou']
DATA_PATH = 'MP_Data'

# Step 1: Collect Keypoints
def collect_keypoints(actions):
    # Your implementation for extracting and saving keypoints (e.g., using Mediapipe)
    print(f"Collecting keypoints for actions: {actions}")
    pass  # Replace with your keypoint extraction logic

# Step 2: Preprocess Data
def preprocess_data_and_create_labels(DATA_PATH, actions, sequence_length=30):
    label_map = {label: num for num, label in enumerate(actions)}
    sequences, labels = [], []

    for action in actions:
        action_path = os.path.join(DATA_PATH, action)
        for sequence in np.array(os.listdir(action_path)).astype(int):
            window = []
            for frame_num in range(sequence_length):
                frame_path = os.path.join(action_path, str(sequence), f"{frame_num}.npy")
                if os.path.exists(frame_path):
                    window.append(np.load(frame_path))
            if len(window) == sequence_length:
                sequences.append(window)
                labels.append(label_map[action])

    X = np.array(sequences)
    y = tf.keras.utils.to_categorical(labels).astype(int)
    return X, y

# Step 3: Create the Model
def create_lstm_model(input_shape, num_classes):
    model = tf.keras.models.Sequential([
        tf.keras.layers.Input(shape=input_shape),
        tf.keras.layers.Bidirectional(tf.keras.layers.LSTM(64, return_sequences=True, activation='relu')),
        tf.keras.layers.Bidirectional(tf.keras.layers.LSTM(128, return_sequences=False, activation='relu')),
        tf.keras.layers.Dense(128, activation='relu', kernel_regularizer=tf.keras.regularizers.l2(0.001)),
        tf.keras.layers.Dropout(0.4),
        tf.keras.layers.Dense(64, activation='relu', kernel_regularizer=tf.keras.regularizers.l2(0.001)),
        tf.keras.layers.Dropout(0.4),
        tf.keras.layers.Dense(num_classes, activation='softmax')
    ])
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.0005),
                  loss='categorical_crossentropy',
                  metrics=['categorical_accuracy'])
    return model

# Step 4: Train the Model
def train_initial_model(DATA_PATH, actions, model_save_path):
    # Collect keypoints
    collect_keypoints(actions)

    # Preprocess data
    X, y = preprocess_data_and_create_labels(DATA_PATH, actions)

    # Create and train the model
    model = create_lstm_model(input_shape=(30, 1662), num_classes=len(actions))
    model.fit(X, y, validation_split=0.1, epochs=50, batch_size=32)

    # Save the model
    model.save(model_save_path)
    print(f"Model saved to {model_save_path}")

    # Delete the dataset
    shutil.rmtree(DATA_PATH)
    print(f"Dataset deleted from {DATA_PATH}")


def add_new_word(model_path, new_word, DATA_PATH, actions):
    """
    Add a new word to the model by fine-tuning with its dataset.

    Args:
        model_path (str): Path to the pre-trained model.
        new_word (str): The new gesture to add.
        DATA_PATH (str): Path to the dataset folder.
        actions (list): Current list of gestures.

    Returns:
        tf.keras.Model: Updated model.
    """
    # Step 1: Update actions with the new word
    actions.append(new_word)

    # Step 2: Collect keypoints for the new word
    collect_keypoints([new_word])

    # Step 3: Preprocess new data
    X_new, y_new = preprocess_data_and_create_labels(DATA_PATH, [new_word])

    # Step 4: Load the existing model
    model = tf.keras.models.load_model(model_path)

    # Step 5: Fine-tune the model
    optimizer = tf.keras.optimizers.Adam(learning_rate=0.0001)  # Lower learning rate for fine-tuning
    model.compile(optimizer=optimizer, loss='categorical_crossentropy', metrics=['categorical_accuracy'])
    model.fit(X_new, y_new, validation_split=0.1, epochs=20, batch_size=32)

    # Step 6: Save the updated model
    updated_model_path = model_path.replace('.keras', '_updated.keras')
    model.save(updated_model_path)
    print(f"Updated model saved to {updated_model_path}")

    # Step 7: Delete the temporary dataset
    shutil.rmtree(DATA_PATH)
    print(f"Temporary dataset deleted from {DATA_PATH}")

    return model

def improve_gesture_with_similarity_check(model_path, gesture, DATA_PATH, actions, similarity_threshold=0.8):
    """
    Improve the recognition of an existing gesture with performance and similarity checks.

    Args:
        model_path (str): Path to the pre-trained model.
        gesture (str): The gesture to improve.
        DATA_PATH (str): Path to the dataset folder.
        actions (list): Current list of gestures.
        similarity_threshold (float): Minimum cosine similarity to accept new data.

    Returns:
        tf.keras.Model: Updated model if improvement is detected.
    """
    # Step 1: Collect keypoints for the gesture
    collect_keypoints([gesture])

    # Step 2: Preprocess data for the gesture
    X_new, y_new = preprocess_data_and_create_labels(DATA_PATH, [gesture])

    # Step 3: Load the existing model
    model = tf.keras.models.load_model(model_path)

    # Step 4: Extract embeddings from the new data
    embedding_model = tf.keras.Model(inputs=model.input, outputs=model.layers[-2].output)  # Last dense layer
    new_embeddings = embedding_model.predict(X_new)

    # Step 5: Compute similarity with existing data
    existing_data = preprocess_data_and_create_labels(DATA_PATH, [gesture])[0]  # Load existing gesture data
    existing_embeddings = embedding_model.predict(existing_data)

    # Compare cosine similarity
    similarities = []
    for new_emb in new_embeddings:
        sim = 1 - cosine(new_emb, np.mean(existing_embeddings, axis=0))  # Mean embedding for gesture
        similarities.append(sim)

    avg_similarity = np.mean(similarities)
    print(f"Average Cosine Similarity for {gesture}: {avg_similarity:.4f}")

    if avg_similarity < similarity_threshold:
        print(f"New data for {gesture} does not meet similarity threshold ({similarity_threshold}).")
        print("Skipping fine-tuning.")
        return model

    # Step 6: Evaluate current performance
    current_loss, current_accuracy = model.evaluate(X_new, y_new, verbose=0)
    print(f"Current Model Performance on {gesture}: Loss = {current_loss:.4f}, Accuracy = {current_accuracy:.4f}")

    # Step 7: Fine-tune the model with the new data
    optimizer = tf.keras.optimizers.Adam(learning_rate=0.0001)  # Lower learning rate for fine-tuning
    model.compile(optimizer=optimizer, loss='categorical_crossentropy', metrics=['categorical_accuracy'])
    history = model.fit(X_new, y_new, validation_split=0.1, epochs=10, batch_size=32, verbose=0)

    # Step 8: Evaluate performance after fine-tuning
    updated_loss, updated_accuracy = model.evaluate(X_new, y_new, verbose=0)
    print(f"Updated Model Performance on {gesture}: Loss = {updated_loss:.4f}, Accuracy = {updated_accuracy:.4f}")

    # Step 9: Compare performance and decide whether to keep updates
    if updated_accuracy > current_accuracy:
        print(f"Improvement detected for {gesture}. Updating the model.")
        improved_model_path = model_path.replace('.keras', '_improved.keras')
        model.save(improved_model_path)
        print(f"Improved model saved to {improved_model_path}")
    else:
        print(f"No significant improvement for {gesture}. Reverting updates.")
        model = tf.keras.models.load_model(model_path)  # Reload the original model

    # Step 10: Delete the temporary dataset for the gesture
    import shutil
    shutil.rmtree(DATA_PATH)
    print(f"Temporary dataset deleted from {DATA_PATH}")

    return model

