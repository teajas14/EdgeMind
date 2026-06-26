from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

INCIDENTS_PATH = Path("data/manuals/incidents")

documents = []

for file in INCIDENTS_PATH.glob("*.txt"):

    with open(file, "r", encoding="utf-8") as f:
        content = f.read()

    documents.append(
        Document(
            page_content=content,
            metadata={"source": file.name}
        )
    )

splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,
    chunk_overlap=50
)

chunks = splitter.split_documents(documents)

print(f"Chunks Created: {len(chunks)}")

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorstore = FAISS.from_documents(
    chunks,
    embeddings
)

vectorstore.save_local("vectorstore")

print("FAISS Vector Store Created Successfully")