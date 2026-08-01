import json
from dataclasses import asdict
from pathlib import Path


def save_metadata(chunks, path):

    metadata = [asdict(chunk) for chunk in chunks]

    path = Path(path)

    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
