
import requests


def ask_llm(prompt):

    url = "http://localhost:11434/api/generate"

    data = {
        "model": "llama3.2",
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(url, json=data, timeout=120)

        response.raise_for_status()

        result = response.json()

        return result["response"]

    except requests.exceptions.RequestException as e:
        return f"Ollama Error: {e}"
