
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout

from models.llm import ask_llm


# ---------------- AI QUESTION CLASSIFIER ----------------

def classify_question(question):

    prompt = f"""
You are an agricultural AI coordinator.

Understand the farmer's question and select exactly ONE category.

Categories:
CROP - Crop recommendation
DISEASE - Plant disease detection
FERTILIZER - Fertilizer recommendation
WEATHER - Weather forecast

Farmer's question: {question}

Reply with only one category name.
"""

    decision = ask_llm(prompt).strip().upper()

    for category in ["CROP", "DISEASE", "FERTILIZER", "WEATHER"]:
        if category in decision:
            return category

    return "UNKNOWN"


# ---------------- EXECUTE SELECTED AGENT ----------------

def execute_agent(category, details):

    output = StringIO()

    try:

        with redirect_stdout(output):

            # CROP AGENT
            if category == "CROP":

                from agents.crop_agent import recommend_crop

                result = recommend_crop(
                    float(details["N"]),
                    float(details["P"]),
                    float(details["K"]),
                    float(details["temperature"]),
                    float(details["humidity"]),
                    float(details["ph"]),
                    float(details["rainfall"])
                )

                if isinstance(result, (tuple, list)) and len(result) == 2:
                    print("Recommended Crop:", result[0])
                    print("AI Explanation:", result[1])
                else:
                    print(result)

            # DISEASE AGENT
            elif category == "DISEASE":

                from agents.disease_agent import detect_disease

                image_path = Path(details["image_path"])

                if not image_path.exists():
                    raise FileNotFoundError("Leaf image not found!")

                result = detect_disease(image_path)

                if isinstance(result, (tuple, list)) and len(result) == 3:
                    disease, confidence, explanation = result
                    print("Predicted Disease:", disease)
                    print("Confidence:", f"{confidence:.2%}")
                    print("Explanation:", explanation)
                else:
                    print(result)

            # FERTILIZER AGENT
            elif category == "FERTILIZER":

                from agents.fertilizer_agent import recommend_fertilizer

                result = recommend_fertilizer(
                    details["crop"],
                    float(details["N"]),
                    float(details["P"]),
                    float(details["K"]),
                    float(details["ph"])
                )

                print("Fertilizer Recommendation:", result)

            # WEATHER AGENT
            elif category == "WEATHER":

                from agents.weather_agent import get_weather

                result = get_weather(details["city"])

                if result is not None:
                    print(result)

            else:
                return "Unknown agent category."

        return output.getvalue().strip() or "Agent executed successfully."

    except Exception as e:
        return f"Agent Error: {str(e)}"


# ---------------- STREAMLIT / FRONTEND FUNCTION ----------------

def process_farmer_question(question, details=None):

    if not question or not question.strip():
        return "Please enter your farming question."

    category = classify_question(question)

    if category == "UNKNOWN":
        return "Sorry, I could not identify your farming request."

    if details is None:
        details = {}

    required_fields = {
        "CROP": ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"],
        "DISEASE": ["image_path"],
        "FERTILIZER": ["crop", "N", "P", "K", "ph"],
        "WEATHER": ["city"]
    }

    missing = [
        field for field in required_fields[category]
        if field not in details or details[field] is None
    ]

    if missing:
        return (
            f"AI selected: {category}\n\n"
            f"Please provide these details: {', '.join(missing)}"
        )

    result = execute_agent(category, details)

    return f"AI Selected Agent: {category}\n\n{result}"


# ---------------- TERMINAL VERSION ----------------

def ai_assistant():

    print("\n===== AGRIAGENT AI ASSISTANT =====")

    question = input("\nAsk your farming question: ")

    category = classify_question(question)

    print("\nAI Selected Agent:", category)

    if category == "CROP":

        details = {
            "N": float(input("Enter Nitrogen: ")),
            "P": float(input("Enter Phosphorus: ")),
            "K": float(input("Enter Potassium: ")),
            "temperature": float(input("Enter Temperature: ")),
            "humidity": float(input("Enter Humidity: ")),
            "ph": float(input("Enter Soil pH: ")),
            "rainfall": float(input("Enter Rainfall: "))
        }

    elif category == "DISEASE":

        image_path = input("Enter leaf image path: ").strip()

        details = {"image_path": image_path}

    elif category == "FERTILIZER":

        details = {
            "crop": input("Enter Crop Name: "),
            "N": float(input("Enter Nitrogen: ")),
            "P": float(input("Enter Phosphorus: ")),
            "K": float(input("Enter Potassium: ")),
            "ph": float(input("Enter Soil pH: "))
        }

    elif category == "WEATHER":

        details = {
            "city": input("Enter your city: ")
        }

    else:
        print("Could not identify your farming request.")
        return

    print("\n===== AGENT RESULT =====")
    print(execute_agent(category, details))
