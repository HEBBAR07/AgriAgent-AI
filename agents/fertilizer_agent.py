
from langchain_ollama import ChatOllama

# Connect to Ollama
llm = ChatOllama(
    model="llama3.2",
    temperature=0
)


def recommend_fertilizer(crop, nitrogen, phosphorus, potassium, ph):

    prompt = f"""
    You are an agricultural fertilizer recommendation assistant.

    Farmer's information:

    Crop: {crop}
    Nitrogen (N): {nitrogen}
    Phosphorus (P): {phosphorus}
    Potassium (K): {potassium}
    Soil pH: {ph}

    Analyse the soil information.

    Explain:
    1. The importance of N, P and K for this crop.
    2. Which nutrients may need attention.
    3. General fertilizer options.
    4. Precautions before applying fertilizers.

    Important:
    - Do not assume units for the soil values.
    - Do not invent exact fertilizer application quantities.
    - Explain that a soil test and local agricultural
      expert should guide the final fertilizer dosage.
    - Use simple language for farmers.
    """

    response = llm.invoke(prompt)

    return response.content


# Test the agent
if __name__ == "__main__":

    print("\n===== AGRIAGENT FERTILIZER RECOMMENDATION =====")

    crop = input("Enter crop name: ")

    nitrogen = float(input("Enter Nitrogen value: "))
    phosphorus = float(input("Enter Phosphorus value: "))
    potassium = float(input("Enter Potassium value: "))
    ph = float(input("Enter soil pH: "))

    result = recommend_fertilizer(
        crop,
        nitrogen,
        phosphorus,
        potassium,
        ph
    )

    print("\n===== FERTILIZER RECOMMENDATION =====")
    print(result)
