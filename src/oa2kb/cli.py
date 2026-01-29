import argparse
from pathlib import Path
from typing import List, Dict

from .export import export_coze_dataset, export_table_dataset
from .history_fetcher import fetch_home_html, parse_msg_list
from .io import load_urls
from .pipeline import run_ingest


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="WeChat OA to KB")
    sub = parser.add_subparsers(dest="command", required=True)

    ingest = sub.add_parser("ingest", help="Fetch and parse articles")
    ingest.add_argument("--input", type=str, help="CSV/Excel with url field")
    ingest.add_argument("--url", action="append", default=[], help="Direct URL")
    ingest.add_argument("--base-dir", type=str, default=".")
    ingest.add_argument("--strict-tables", action="store_true", default=True)
    ingest.add_argument("--no-strict-tables", dest="strict_tables", action="store_false")

    exp = sub.add_parser("export-coze", help="Export Coze dataset")
    exp.add_argument("--base-dir", type=str, default=".")
    exp.add_argument(
        "--chunks",
        type=str,
        default="data/processed/chunks.jsonl",
    )
    exp.add_argument(
        "--out",
        type=str,
        default="data/exports/coze_text.jsonl",
    )

    exp_t = sub.add_parser("export-tables", help="Export table dataset")
    exp_t.add_argument("--base-dir", type=str, default=".")
    exp_t.add_argument(
        "--tables",
        type=str,
        default="data/processed/tables.jsonl",
    )
    exp_t.add_argument(
        "--out",
        type=str,
        default="data/exports/coze_tables.jsonl",
    )

    hist = sub.add_parser("history", help="Fetch history home and parse urls")
    hist.add_argument("--biz", type=str, required=True)
    hist.add_argument("--cookie", type=str, default="")
    hist.add_argument("--user-agent", type=str, default="")
    hist.add_argument(
        "--out",
        type=str,
        default="data/processed/history_urls.jsonl",
    )

    return parser.parse_args()


def _build_url_rows(urls: List[str]) -> List[Dict[str, str]]:
    return [{"url": u} for u in urls if u.strip()]


def main() -> None:
    args = _parse_args()
    base_dir = Path(args.base_dir).resolve()

    if args.command == "ingest":
        rows: List[Dict[str, str]] = []
        if args.input:
            rows.extend(load_urls(args.input))
        if args.url:
            rows.extend(_build_url_rows(args.url))
        if not rows:
            raise SystemExit("No input provided. Use --input or --url")

        run_ingest(rows, base_dir, strict_tables=args.strict_tables)
        return

    if args.command == "export-coze":
        chunks = base_dir / args.chunks
        out = base_dir / args.out
        export_coze_dataset(chunks, out)
        return

    if args.command == "export-tables":
        tables = base_dir / args.tables
        out = base_dir / args.out
        export_table_dataset(tables, out)
        return

    if args.command == "history":
        if not args.cookie:
            raise SystemExit("Missing --cookie for history fetch")
        html = fetch_home_html(args.biz, args.cookie, args.user_agent)
        rows = parse_msg_list(html)
        out = base_dir / args.out
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", encoding="utf-8") as f:
            for row in rows:
                f.write(
                    f\"{row.get('author','')}\\t{row.get('title','')}\\t{row.get('url','')}\\n\"
                )
        return


if __name__ == "__main__":
    main()
