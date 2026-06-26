from langchain_huggingface import HuggingFaceEmbeddings

print("Loading embedding model...")

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

test_embedding = embeddings.embed_query(
    "Bearing failure in conveyor motor"
)

print(f"Embedding Dimension: {len(test_embedding)}")
print("Embedding Created Successfully")