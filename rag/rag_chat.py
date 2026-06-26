from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import ollama

# Load embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Load vector store
vectorstore = FAISS.load_local(
    "vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)

# User query
query = input("Ask a maintenance question: ")

docs = vectorstore.similarity_search(
    query,
    k=2
)

# Retrieve context
docs = vectorstore.similarity_search(query, k=2)

context = "\n\n".join(
    [doc.page_content for doc in docs]
)

# Prompt
prompt = f"""
You are an industrial maintenance assistant.

Use ONLY the provided context to answer.

Context:
{context}

Question:
{query}

Answer:
"""

# Send to Llama 3
response = ollama.chat(
    model="llama3",
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ]
)

print("\nAI Response:\n")
print(response["message"]["content"])