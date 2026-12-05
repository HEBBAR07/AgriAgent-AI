
import joblib
import pandas as pd
import sys
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Use shared Groq AI connection
from models.llm import ask_llm

# Load trained ML model
model_data = joblib.load(BASE_DIR / "models" / "crop_model.pkl")

model = model_data["model"]
features = model_data["features"]


def recommend_crop(N, P, K, temperature, humidity, ph, rainfall):

    # Prepare input data
    input_data = pd.DataFrame(
        [[N, P, K, temperature, humidity, ph, rainfall]],
        columns=features
    )

    # Machine Learning prediction
    prediction = model.predict(input_data)[0]

    # Ask AI to explain the prediction
    prompt = f"""
    The ML model predicted that the suitable crop is {prediction}.

    Explain why this crop may be suitable for a farmer.

    Soil and climate conditions:
    Nitrogen: {N}
    Phosphorus: {P}
    Potassium: {K}
    Temperature: {temperature}
    Humidity: {humidity}
    Soil pH: {ph}
    Rainfall: {rainfall}

    Give a simple explanation.
    """

    explanation = ask_llm(prompt)

    return prediction, explanation


# Run the agent
if __name__ == "__main__":

    print("\n===== AGRIAGENT CROP RECOMMENDATION =====")

    crop, explanation = recommend_crop(
        90, 42, 43, 20.8, 82, 6.5, 202
    )

    print("\nML Predicted Crop:", crop)

    print("\nAI Explanation:")
    print(explanation)
