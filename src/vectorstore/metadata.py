import json
from dataclasses import asdict


def save_metadata(
    chunks,
    path
):

    metadata = [
        asdict(chunk)
        for chunk in chunks
    ]

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            metadata,
            f,
            ensure_ascii=False,
            indent=2
        )