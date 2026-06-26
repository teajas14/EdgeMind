from pathlib import Path

INCIDENTS_PATH = Path("data/manuals/incidents")

for file in INCIDENTS_PATH.glob("*.txt"):
    print("=" * 50)
    print("FILE:", file.name)
    print("=" * 50)

    with open(file, "r", encoding="utf-8") as f:
        content = f.read()

    print(content)
    print()