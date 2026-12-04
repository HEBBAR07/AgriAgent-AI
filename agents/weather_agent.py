
import requests

API_KEY = "19d0ccb018254a31fef585aa2abd8d53"


def get_weather(city):

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    response = requests.get(url, params=params, timeout=15)

    data = response.json()

    if response.status_code == 200:

        temperature = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        description = data["weather"][0]["description"]

        print("\n===== WEATHER FORECAST =====")
        print("City:", city)
        print("Temperature:", temperature, "°C")
        print("Humidity:", humidity, "%")
        print("Weather:", description)

    else:
        print("Weather API Error:", data.get("message"))
