from pathlib import Path
from langchain_core.documents import Document

INCIDENTS_PATH = Path("data/manuals/incidents")

documents = []

for file in INCIDENTS_PATH.glob("*.txt"):

    with open(file, "r", encoding="utf-8") as f:
        content = f.read()

    doc = Document(
        page_content=content,
        metadata={
            "source": file.name
        }
    )

    documents.append(doc)

print(f"Total Documents Loaded: {len(documents)}")

print("\nFirst Document:\n")
print(documents[0].page_content)

print("\nMetadata:")
print(documents[0].metadata)