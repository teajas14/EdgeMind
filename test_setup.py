import streamlit
import langchain
import faiss
import pandas
import numpy
from sentence_transformers import SentenceTransformer

print("✅ Streamlit OK")
print("✅ LangChain OK")
print("✅ FAISS OK")
print("✅ Pandas OK")
print("✅ NumPy OK")
print("✅ Sentence Transformers OK")

model = SentenceTransformer("all-MiniLM-L6-v2")

print("✅ Embedding Model Loaded")