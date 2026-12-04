
from coordinator.ai_coordinator import ai_assistant
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


# 1. Crop Recommendation Agent
def crop_agent():

    from agents.crop_agent import recommend_crop

    print("\n===== CROP RECOMMENDATION =====")

    N = float(input("Enter Nitrogen: "))
    P = float(input("Enter Phosphorus: "))
    K = float(input("Enter Potassium: "))
    temperature = float(input("Enter Temperature: "))
    humidity = float(input("Enter Humidity: "))
    ph = float(input("Enter Soil pH: "))
    rainfall = float(input("Enter Rainfall: "))

    crop, explanation = recommend_crop(
        N, P, K, temperature, humidity, ph, rainfall
    )

    print("\nPredicted Crop:", crop)
    print("\nAI Explanation:")
    print(explanation)


# 2. Plant Disease Detection Agent
def disease_agent():

    from agents.disease_agent import detect_disease

    print("\n===== PLANT DISEASE DETECTION =====")

    image_path = input(
        "Enter leaf image path (or press Enter for test_leaf.jpg): "
    ).strip()

    if not image_path:
        image_path = BASE_DIR / "data" / "test_leaf.jpg"
    else:
        image_path = Path(image_path)

    if not image_path.exists():
        print("Image not found. Please check the image path.")
        return

    disease, confidence, explanation = detect_disease(image_path)

    print("\nPredicted Disease:", disease)
    print("Confidence:", f"{confidence:.2%}")
    print("\nAI Explanation:")
    print(explanation)


# 3. Fertilizer Recommendation Agent
def fertilizer_agent():

    from agents.fertilizer_agent import recommend_fertilizer

    print("\n===== FERTILIZER RECOMMENDATION =====")

    crop = input("Enter Crop Name: ")

    N = float(input("Enter Nitrogen: "))
    P = float(input("Enter Phosphorus: "))
    K = float(input("Enter Potassium: "))
    ph = float(input("Enter Soil pH: "))

    result = recommend_fertilizer(crop, N, P, K, ph)

    print("\n===== RECOMMENDATION =====")
    print(result)


# 4. Weather Forecast Agent
def weather_agent():

    from agents.weather_agent import get_weather

    print("\n===== WEATHER FORECAST =====")

    city = input("Enter your city: ")

    get_weather(city)


# Main Coordinator
def main():

    while True:

        print("\n================================")
        print("       WELCOME TO AGRIAGENT")
        print("================================")

        print("1. Crop Recommendation")
        print("2. Plant Disease Detection")
        print("3. Fertilizer Recommendation")
        print("4. Weather Forecast")
        print("5. AI Assistant")
        print("6. Exit")

        choice = input("\nEnter your choice: ").strip()

        try:

            if choice == "1":
                crop_agent()

            elif choice == "2":
                disease_agent()

            elif choice == "3":
                fertilizer_agent()

            elif choice == "4":
                weather_agent()

            elif choice == "5":
                ai_assistant()

            elif choice == "6":
                print("\nThank you for using AgriAgent!")
                break

            else:
                print("\nInvalid choice. Please try again.")

        except Exception as e:
            print("\nSomething went wrong:", e)


if __name__ == "__main__":
    main()
