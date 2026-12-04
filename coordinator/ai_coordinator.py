
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout
import re

from models.llm import ask_llm


# ---------------- AI QUESTION CLASSIFIER ----------------

def classify_question(question):
    agents = classify_agents(question)
    return agents[0] if agents else "UNKNOWN"


# ---------------- MULTI-AGENT CLASSIFIER ----------------

def classify_agents(question):

    prompt = f"""
You are AgriAgent's intelligent coordinator.

Select ALL agents required for the farmer's question.

Available agents:
CROP
DISEASE
FERTILIZER
WEATHER

Rules:
- CROP: Crop selection or crop recommendation.
- DISEASE: Plant disease, leaf symptoms or infections.
- FERTILIZER: Fertilizer, nutrients or soil treatment.
- WEATHER: Weather, rain or forecast.
- Select multiple agents when needed.
- Do not select unrelated agents.

Farmer's question:
{question}

Reply ONLY with agent names separated by commas.
"""

    try:
        decision = ask_llm(prompt).upper()
        selected = []

        for agent in ["CROP", "DISEASE", "FERTILIZER", "WEATHER"]:
            if re.search(rf"\b{agent}\b", decision):
                selected.append(agent)

        if selected:
            return selected

    except Exception:
        pass

    q = question.lower()

    keywords = {
        "CROP": ["crop", "grow", "cultivate", "plant"],
        "DISEASE": ["disease", "leaf", "infection", "yellow leaves", "spots"],
        "FERTILIZER": ["fertilizer", "fertiliser", "nutrient", "urea"],
        "WEATHER": ["weather", "rain", "forecast", "temperature"]
    }

    selected = []

    for agent, words in keywords.items():
        if any(word in q for word in words):
            selected.append(agent)

    return selected


# ---------------- INPUT VALIDATION ----------------

def has_fields(details, fields):

    for field in fields:
        value = details.get(field)

        if value is None:
            return False

        if isinstance(value, str) and not value.strip():
            return False

    return True


# ---------------- CAPTURE AGENT OUTPUT ----------------

def run_agent_function(function):

    output = StringIO()

    with redirect_stdout(output):
        result = function()

    printed = output.getvalue().strip()

    if printed:
        return printed

    if result is not None:
        return str(result)

    return "Agent completed without returning a result."


# ---------------- EXTRACT PREVIOUS CONTEXT ----------------

def extract_previous_context(conversation_history):

    context = []

    for message in conversation_history:

        role = message.get("role", "user")
        content = message.get("content", "")

        if content:
            context.append(f"{role.upper()}: {content}")

    return "\n".join(context)


# ---------------- CROP AGENT ----------------

def run_crop_agent(details):

    from agents.crop_agent import recommend_crop

    output = StringIO()

    with redirect_stdout(output):

        result = recommend_crop(
            float(details["N"]),
            float(details["P"]),
            float(details["K"]),
            float(details["temperature"]),
            float(details["humidity"]),
            float(details["ph"]),
            float(details["rainfall"])
        )

    printed = output.getvalue().strip()

    crop_name = None
    explanation = None

    if isinstance(result, (tuple, list)) and len(result) >= 2:
        crop_name = str(result[0]).strip()
        explanation = str(result[1])

    elif result is not None:
        explanation = str(result)

    if printed:
        explanation = printed

    return crop_name, explanation or "No crop explanation returned."


# ---------------- EXECUTE AGENT ----------------

def execute_agent(category, details):

    try:

        if category == "CROP":

            crop, explanation = run_crop_agent(details)

            return f"Recommended Crop: {crop}\n{explanation}"

        elif category == "DISEASE":

            from agents.disease_agent import detect_disease

            return run_agent_function(
                lambda: detect_disease(
                    Path(details["image_path"])
                )
            )

        elif category == "FERTILIZER":

            from agents.fertilizer_agent import recommend_fertilizer

            return run_agent_function(
                lambda: recommend_fertilizer(
                    details["crop"],
                    float(details["N"]),
                    float(details["P"]),
                    float(details["K"]),
                    float(details["ph"])
                )
            )

        elif category == "WEATHER":

            from agents.weather_agent import get_weather

            return run_agent_function(
                lambda: get_weather(details["city"])
            )

        return "Unknown agent category."

    except Exception as e:
        return f"Agent Error: {str(e)}"


# ---------------- STREAMLIT FUNCTION ----------------

def process_farmer_question(question, details=None):

    return collaborate_agents(question, details)


# ---------------- TERMINAL VERSION ----------------

def ai_assistant():

    print("\n===== AGRIAGENT AI ASSISTANT =====")

    question = input("\nAsk your farming question: ")

    details = {}

    print("\nEnter your farming details.")

    details["N"] = float(input("Nitrogen: "))
    details["P"] = float(input("Phosphorus: "))
    details["K"] = float(input("Potassium: "))
    details["temperature"] = float(input("Temperature: "))
    details["humidity"] = float(input("Humidity: "))
    details["ph"] = float(input("Soil pH: "))
    details["rainfall"] = float(input("Rainfall: "))
    details["crop"] = input("Crop name (optional): ").strip()
    details["city"] = input("City (optional): ").strip()

    image_path = input("Leaf image path (optional): ").strip()

    if image_path:
        details["image_path"] = image_path

    print("\n===== AGRIAGENT RESULT =====")
    print(collaborate_agents(question, details))


# ---------------- MULTI-AGENT COLLABORATION ----------------

def collaborate_agents(question, details=None, conversation_history=None):

    if not question or not question.strip():
        return "Please enter your farming question."

    if details is None:
        details = {}

    if conversation_history is None:
        conversation_history = []

    previous_context = extract_previous_context(conversation_history)

    # BUILD CONTEXT-AWARE QUESTION

    context_prompt = f"""
You are AgriAgent.

Previous conversation:
{previous_context}

Current farmer question:
{question}

Understand the current question using the previous conversation.
Identify the actual farming task being requested.

Return a short, clear description of the current task.
Do not answer the farmer.
"""

    try:
        contextual_question = ask_llm(context_prompt)
    except Exception:
        contextual_question = question

    # CLASSIFY USING CURRENT QUESTION AND CONTEXT

    selected_agents = classify_agents(
        question + "\n" + str(contextual_question)
    )

    # DETERMINE PREVIOUS CROP RECOMMENDATION

    previous_crop = None

    for message in reversed(conversation_history):

        if message.get("role") == "assistant":

            match = re.search(
                r"Recommended Crop:\s*([A-Za-z][A-Za-z ]*)",
                message.get("content", ""),
                re.IGNORECASE
            )

            if match:
                previous_crop = match.group(1).strip()
                break

    # REUSE PREVIOUS CROP WHEN NECESSARY

    if (
        not details.get("crop")
        and previous_crop
        and "FERTILIZER" in selected_agents
    ):
        details["crop"] = previous_crop

    results = []
    missing_inputs = []

    recommended_crop = None

    # STEP 1: CROP AGENT

    if "CROP" in selected_agents:

        crop_fields = [
            "N", "P", "K", "temperature",
            "humidity", "ph", "rainfall"
        ]

        if has_fields(details, crop_fields):

            recommended_crop, explanation = run_crop_agent(details)

            results.append(
                "CROP AGENT:\n"
                f"Recommended Crop: {recommended_crop}\n"
                f"Explanation: {explanation}"
            )

        else:
            missing_inputs.append(
                "Crop Agent needs N, P, K, temperature, "
                "humidity, pH and rainfall."
            )

    # STEP 2: DISEASE AGENT

    if "DISEASE" in selected_agents:

        if has_fields(details, ["image_path"]):

            result = execute_agent("DISEASE", details)

            results.append("DISEASE AGENT:\n" + str(result))

        else:
            missing_inputs.append(
                "Disease Agent needs a leaf image."
            )

    # STEP 3: FERTILIZER AGENT

    if "FERTILIZER" in selected_agents:

        fertilizer_details = details.copy()

        if not fertilizer_details.get("crop"):
            if recommended_crop:
                fertilizer_details["crop"] = recommended_crop
            elif previous_crop:
                fertilizer_details["crop"] = previous_crop

        fertilizer_fields = ["crop", "N", "P", "K", "ph"]

        if has_fields(fertilizer_details, fertilizer_fields):

            result = execute_agent(
                "FERTILIZER",
                fertilizer_details
            )

            results.append("FERTILIZER AGENT:\n" + str(result))

        else:
            missing_inputs.append(
                "Fertilizer Agent needs crop name, N, P, K and pH."
            )

    # STEP 4: WEATHER AGENT

    if "WEATHER" in selected_agents:

        if has_fields(details, ["city"]):

            result = execute_agent("WEATHER", details)

            results.append("WEATHER AGENT:\n" + str(result))

        else:
            missing_inputs.append(
                "Weather Agent needs a city name."
            )

    # STEP 5: GENERAL QUESTION

    if not results and not missing_inputs:

        return ask_llm(
            f"""
You are AgriAgent, an agricultural assistant.

Previous conversation:
{previous_context}

Farmer's current question:
{question}

Provide a helpful answer using the previous context.
"""
        )

    # STEP 6: CHECK RESULTS

    if not results:

        return (
            "Selected Agents: "
            + ", ".join(selected_agents)
            + "\n\n"
            + "\n".join(missing_inputs)
        )

    combined_results = "\n\n".join(results)

    # STEP 7: FINAL AI COORDINATOR

    prompt = f"""
You are AgriAgent, an intelligent agricultural AI coordinator.

PREVIOUS CONVERSATION:
{previous_context}

FARMER'S CURRENT QUESTION:
{question}

UNDERSTOOD TASK:
{contextual_question}

SELECTED AGENTS:
{', '.join(selected_agents)}

SPECIALIST RESULTS:
{combined_results}

MISSING INFORMATION:
{missing_inputs if missing_inputs else 'None'}

INSTRUCTIONS:

1. Use previous conversation when answering follow-up questions.
2. Combine all specialist results into one answer.
3. Explain crop recommendations.
4. Explain fertilizer recommendations.
5. Explain disease findings if available.
6. Explain weather information if available.
7. Give practical next steps.
8. Never invent weather forecasts, soil readings or disease findings.
9. Do not claim an agent ran if it did not.
10. Reuse the previously recommended crop when the farmer asks about its fertilizer.
11. Do not ask for information already available in the conversation.

Use simple language that farmers can understand.
"""

    try:

        final_answer = ask_llm(prompt)

        return (
            "===== SPECIALIST AGENT RESULTS =====\n\n"
            + combined_results
            + "\n\n===== FINAL AGRIAGENT SOLUTION =====\n\n"
            + str(final_answer)
            + (
                "\n\n===== MISSING INFORMATION =====\n"
                + "\n".join(missing_inputs)
                if missing_inputs else ""
            )
        )

    except Exception as e:

        return (
            combined_results
            + f"\n\nAI Summary Error: {str(e)}"
        )
