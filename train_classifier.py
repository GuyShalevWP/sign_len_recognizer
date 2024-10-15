import pickle  # For loading and saving model and data
import numpy as np  # For data manipulation
from sklearn.model_selection import train_test_split  # For splitting data into training and testing sets
from sklearn.ensemble import RandomForestClassifier  # The machine learning model (Random Forest Classifier)
from sklearn.metrics import accuracy_score  # To calculate the accuracy of the model

# Load the preprocessed data and labels from a pickle file
data_dict = pickle.load(open('./data.pickle', 'rb'))

# Convert the data and labels into NumPy arrays
data = np.asarray(data_dict['data'])
labels = np.asarray(data_dict['labels'])

# Split the data into training and testing sets
# test_size=0.2 means 20% of the data will be used for testing, 80% for training
# stratify ensures that the split maintains the proportion of labels (i.e., class balance)
x_train, x_test, y_train, y_test = train_test_split(data, labels, test_size=0.2, shuffle=True, stratify=labels)

# Initialize a RandomForestClassifier model
model = RandomForestClassifier()

# Train the model using the training data (x_train) and labels (y_train)
model.fit(x_train, y_train)

# Predict the labels for the test data (x_test)
y_predict = model.predict(x_test)

# Calculate the accuracy of the model by comparing the predictions with the actual labels (y_test)
score = accuracy_score(y_predict, y_test)

# Print the percentage of correctly classified samples
print('{}% of samples were classified correctly !'.format(score * 100))

# Save the trained model to a pickle file
f = open('model.p', 'wb')
pickle.dump({'model': model}, f)
f.close()
