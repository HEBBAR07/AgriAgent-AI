from models.llm import ask_llm

answer = ask_llm(
    "Explain why soil nutrients are important for crops."
)

print("\n===== AGENT AI RESPONSE =====")
print(answer)