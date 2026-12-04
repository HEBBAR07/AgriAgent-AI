
import os
import streamlit as st
from groq import Groq


def ask_llm(prompt):
    try:
        api_key = os.environ.get("GROQ_API_KEY")

        if not api_key:
            api_key = st.secrets.get("GROQ_API_KEY")

        if not api_key:
            return "Error: GROQ_API_KEY is missing."

        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1024
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"AI Error: {e}"
