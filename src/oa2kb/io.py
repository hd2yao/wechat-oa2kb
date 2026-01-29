import csv
from pathlib import Path
from typing import List, Dict


def load_urls(input_path: str) -> List[Dict[str, str]]:
    path = Path(input_path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    if path.suffix.lower() in {".xlsx", ".xls"}:
        return _load_from_excel(path)
    if path.suffix.lower() in {".csv"}:
        return _load_from_csv(path)

    raise ValueError("Unsupported input type. Use .xlsx/.xls or .csv")


def _load_from_csv(path: Path) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({k.strip(): (v or "").strip() for k, v in row.items()})
    return rows


def _load_from_excel(path: Path) -> List[Dict[str, str]]:
    try:
        import pandas as pd
    except ImportError as exc:
        raise RuntimeError(
            "pandas is required for Excel input. Install requirements.txt"
        ) from exc

    df = pd.read_excel(path)
    records = df.to_dict(orient="records")
    cleaned: List[Dict[str, str]] = []
    for row in records:
        cleaned.append({
            str(k).strip(): ("" if row[k] is None else str(row[k]).strip())
            for k in row.keys()
        })
    return cleaned
