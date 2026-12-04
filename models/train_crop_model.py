
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# Find project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load dataset
data_path = BASE_DIR / "data" / "Crop_recommendation.csv"

df = pd.read_csv(data_path)

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)
print("\nFirst five records:")
print(df.head())

# Separate input features and output label
X = df.drop("label", axis=1)
y = df["label"]

# Split dataset into training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\nTraining the Random Forest model...")

# Create model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# Train model
model.fit(X_train, y_train)

# Make predictions
predictions = model.predict(X_test)

# Evaluate model
accuracy = accuracy_score(y_test, predictions)

print("\n===== MODEL EVALUATION =====")
print("Accuracy:", round(accuracy * 100, 2), "%")
print("\nClassification Report:")
print(classification_report(y_test, predictions))

# Save trained model and feature names
model_path = BASE_DIR / "models" / "crop_model.pkl"
joblib.dump(
    {
        "model": model,
        "features": list(X.columns)
    },
    model_path
)

print("\nCrop prediction model saved successfully!")
print("Location:", model_path)
