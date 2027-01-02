import json
import random
from pathlib import Path

from langfuse import get_client

from text2sql import config

DATASET = "text2sql-golden"
PER_GROUP = 3
GOLDEN = Path(__file__).parents[1] / "data" / "golden_data.jsonl"


def main():
    groups = {}
    lines = GOLDEN.read_text(encoding="utf-8").splitlines()
    for number, line in enumerate(lines, 1):
        if line.strip():
            row = json.loads(line)
            groups.setdefault(row["status"], []).append((number, row))

    langfuse = get_client()
    langfuse.create_dataset(name=DATASET)
    picker = random.Random(42)
    for group in groups.values():
        for number, row in picker.sample(group, min(PER_GROUP, len(group))):
            langfuse.create_dataset_item(
                dataset_name=DATASET,
                id=f"{DATASET}-line-{number}",
                input={"schema": row["schema"], "question": row["question"]},
                expected_output={"status": row["status"], "tables": row["tables"]},
            )
    langfuse.flush()
    print("Uploaded to", DATASET)


if __name__ == "__main__":
    main()