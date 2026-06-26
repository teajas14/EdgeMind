import ollama

response = ollama.chat(
    model="llama3",
    messages=[
        {
            "role": "user",
            "content": "What is bearing failure?"
        }
    ]
)

print(response["message"]["content"])