from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorstore = FAISS.load_local(
    "vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)

query = "What causes abnormal vibration in a conveyor motor?"

results = vectorstore.similarity_search(
    query,
    k=2
)

print(f"Retrieved {len(results)} results\n")

for i, doc in enumerate(results, start=1):
    print("=" * 50)
    print(f"Result {i}")
    print("=" * 50)
    print(doc.page_content)
    print("\nMetadata:", doc.metadata)
    print()