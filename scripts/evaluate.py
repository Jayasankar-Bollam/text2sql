import json
import sys
from pathlib import Path

from langfuse import get_client

from text2sql.pipeline import pipeline, tracer

GOLDEN = Path(__file__).parents[1] / "data" / "golden_data.jsonl"
PREFIXES = {"REFUSED": "refused", "MISSING": "missing", "UNCLEAR": "clarify"}


def status(result):
    if result["sql_query"]:
        return "sql"
    first = result["conditions_applied"][0].split(":")[0]
    return PREFIXES.get(first, "unknown")


def main():
    rows = [json.loads(line) for line in open(GOLDEN, encoding="utf-8") if line.strip()]
    if len(sys.argv) > 1:
        limit = int(sys.argv[1])
        rows = rows[:: max(1, len(rows) // limit)][:limit]
    scores = {"status": [], "tables": []}

    for row in rows:
        try:
            result = pipeline.invoke({"schema": row["schema"], "question": row["question"]})
        except Exception as error:
            print("ERROR:", error)
            continue
        got = {"status": status(result), "tables": sorted(result["tables_used"])}
        for field in scores:
            value = float(got[field] == row[field])
            scores[field].append(value)
            if not value:
                print(f"{row['question']} | {field}: expected {row[field]}, got {got[field]}")
            if tracer:
                get_client().create_score(
                    trace_id=tracer.last_trace_id, name=field + "_match", value=value)

    for field, values in scores.items():
        if values:
            print(f"{field:8} {sum(values) / len(values):.0%}")
    if tracer:
        get_client().flush()


if __name__ == "__main__":
    main()