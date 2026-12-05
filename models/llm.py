
import os
import streamlit as st
from groq import Groq


def ask_llm(prompt):

    try:
        # Get Groq API key from environment
        api_key = os.environ.get("GROQ_API_KEY")

        # If not found, check Streamlit secrets
        if not api_key:
            try:
                api_key = st.secrets["GROQ_API_KEY"]
            except Exception:
                api_key = None

        if not api_key:
            return "Error: GROQ_API_KEY is missing. Configure your API key."

        # Connect to Groq
        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "user",
                    "content": str(prompt)
                }
            ],
            temperature=0.3,
            max_tokens=1024
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"AI Error: {str(e)}"
