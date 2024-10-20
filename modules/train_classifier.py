import pickle
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

class ModelTrainer:
    def __init__(self, data_file='./datasets/data.pickle'):
        """
        Initializes the ModelTrainer with the dataset file.

        :param data_file: Path to the dataset file (pickle).
        """
        self.data_file = data_file

    def train_model(self):
        """
        Loads the dataset, trains a RandomForestClassifier, evaluates it, and saves the trained model.
        """
        # Load the dataset from the pickle file
        with open(self.data_file, 'rb') as f:
            data_dict = pickle.load(f)

        data = np.asarray(data_dict['data'])  # Features (hand landmarks)
        labels = np.asarray(data_dict['labels'])  # Labels (gesture classes)

        # Split data into training and testing sets
        x_train, x_test, y_train, y_test = train_test_split(data, labels, test_size=0.2, stratify=labels)

        # Train a RandomForestClassifier
        model = RandomForestClassifier()
        model.fit(x_train, y_train)

        # Evaluate the model
        y_predict = model.predict(x_test)
        score = accuracy_score(y_predict, y_test)
        print(f'{score * 100}% of samples were classified correctly!')

        # Save the trained model to a pickle file
        with open('./models/model.p', 'wb') as f:
            pickle.dump({'model': model}, f)
