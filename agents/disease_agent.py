
from transformers import pipeline
from pathlib import Path
import sys

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Shared Groq AI connection
from models.llm import ask_llm

# Load pretrained plant disease detection model
print("Loading Plant Disease Detection Model...")

disease_model = pipeline(
    "image-classification",
    model="neghani/plantvillage-mobilenetv2"
)

print("Disease Detection Model Loaded Successfully!")


def detect_disease(image_path):

    # Predict disease from leaf image
    predictions = disease_model(
        str(image_path),
        top_k=3
    )

    best_prediction = predictions[0]

    disease = best_prediction["label"]
    confidence = best_prediction["score"]

    # Check confidence
    if confidence < 0.5:
        return disease, confidence, (
            "The model is uncertain. Please upload a clearer "
            "leaf image or consult an agricultural expert."
        )

    # Ask Groq AI to explain the result
    prompt = f"""
    A plant disease classification model predicted: {disease}.

    Model confidence: {confidence:.2%}.

    Explain this possible plant condition in simple language.

    Include:
    1. What the predicted condition means.
    2. Common symptoms.
    3. General preventive measures.
    4. Why expert confirmation may be needed.

    Do not claim this is a confirmed diagnosis.
    """

    explanation = ask_llm(prompt)

    return disease, confidence, explanation


# Test the agent
if __name__ == "__main__":

    image_path = BASE_DIR / "data" / "test_leaf.jpg"

    if not image_path.exists():
        print("Please add a leaf image named test_leaf.jpg")
    else:
        print("\n===== AGRIAGENT DISEASE DETECTION =====")

        disease, confidence, explanation = detect_disease(
            image_path
        )

        print("\nPredicted Disease:", disease)
        print("Confidence:", f"{confidence:.2%}")

        print("\nAI Explanation:")
        print(explanation)
