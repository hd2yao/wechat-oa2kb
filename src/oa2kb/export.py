import json
from pathlib import Path
from typing import Iterable, Dict


def export_coze_dataset(chunks_jsonl: Path, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with chunks_jsonl.open("r", encoding="utf-8") as src, out_path.open(
        "w", encoding="utf-8"
    ) as dst:
        for line in src:
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            payload = {
                "title": item.get("title", ""),
                "text": item.get("text", ""),
                "source_url": item.get("source_url", ""),
                "metadata": {
                    "article_id": item.get("article_id"),
                    "chunk_id": item.get("chunk_id"),
                },
            }
            dst.write(json.dumps(payload, ensure_ascii=False) + "\n")


def export_table_dataset(tables_jsonl: Path, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tables_jsonl.open("r", encoding="utf-8") as src, out_path.open(
        "w", encoding="utf-8"
    ) as dst:
        for line in src:
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            payload = {
                "title": item.get("title", ""),
                "table": item.get("rows", []),
                "source_url": item.get("source_url", ""),
                "metadata": {
                    "article_id": item.get("article_id"),
                    "table_id": item.get("table_id"),
                    "source": item.get("source"),
                },
            }
            dst.write(json.dumps(payload, ensure_ascii=False) + "\n")
