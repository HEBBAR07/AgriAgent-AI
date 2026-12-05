
import streamlit as st
import requests


def get_weather(city):

    try:
        API_KEY = st.secrets["OPENWEATHER_API_KEY"]

        url = "https://api.openweathermap.org/data/2.5/weather"

        params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric"
        }

        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        data = response.json()

        if response.status_code != 200:
            return {
                "error": data.get("message", "Weather API Error")
            }

        return {
            "city": data.get("name", city),
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "description": data["weather"][0]["description"]
        }

    except Exception as e:
        return {"error": str(e)}
