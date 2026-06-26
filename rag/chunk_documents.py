from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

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

print(f"Documents Loaded: {len(documents)}")
print(f"Chunks Created: {len(chunks)}")

print("\nFirst Chunk:\n")
print(chunks[0].page_content)

print("\nMetadata:")
print(chunks[0].metadata)