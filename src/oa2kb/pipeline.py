import json
from pathlib import Path
from typing import Dict, Iterable, List

from tqdm import tqdm

from .assets import download_asset
from .chunker import split_text
from .config import Paths
from .fetcher import fetch_html
from .models import Article, TableData
from .ocr_table import extract_table_from_image
from .parser import parse_wechat_html, make_article_id


def run_ingest(
    urls: Iterable[Dict[str, str]],
    base_dir: Path,
    strict_tables: bool = True,
) -> List[Article]:
    paths = Paths(base_dir)
    paths.raw_html_dir.mkdir(parents=True, exist_ok=True)
    paths.processed_dir.mkdir(parents=True, exist_ok=True)
    paths.assets_images_dir.mkdir(parents=True, exist_ok=True)
    paths.assets_charts_dir.mkdir(parents=True, exist_ok=True)

    articles: List[Article] = []

    for row in tqdm(list(urls), desc="ingest"):
        url = _pick_url(row)
        if not url:
            continue

        article_id = make_article_id(url)
        html_path = paths.raw_html_dir / f"{article_id}.html"
        html = fetch_html(url, html_path)
        article = parse_wechat_html(html, url)

        # Attach source metadata if provided
        if row:
            article.meta["source_row"] = row
            _fill_from_row(article, row)

        # Download images
        for img in article.images:
            img.local_path = download_asset(
                img.url, paths.assets_images_dir / article.id
            )

        # Download charts (also treated as candidate tables)
        for chart in article.charts:
            chart.local_path = download_asset(
                chart.url, paths.assets_charts_dir / article.id
            )

        # Strict table reconstruction
        if strict_tables:
            article.tables.extend(_tables_from_chart_images(article))

        articles.append(article)

    _write_articles(articles, paths.processed_dir / "articles.jsonl")
    _write_chunks(articles, paths.processed_dir / "chunks.jsonl")
    _write_tables(articles, paths.processed_dir / "tables.jsonl")

    return articles


def _tables_from_chart_images(article: Article) -> List[TableData]:
    tables: List[TableData] = []
    for chart in article.charts:
        if not chart.local_path:
            continue
        rows = extract_table_from_image(chart.local_path)
        tables.append(
            TableData(
                source="image",
                rows=rows,
                image_path=chart.local_path,
                note="ocr",
            )
        )
    return tables


def _pick_url(row: Dict[str, str]) -> str:
    for key in ["url", "URL", "链接", "地址"]:
        val = (row.get(key) or "").strip()
        if val:
            return val
    return ""


def _fill_from_row(article: Article, row: Dict[str, str]) -> None:
    if not article.title:
        article.title = (row.get("标题") or row.get("title") or "").strip()
    if not article.author:
        author = (row.get("作者") or row.get("author") or "").strip()
        article.author = author or None


def _write_articles(articles: List[Article], out_path: Path) -> None:
    with out_path.open("w", encoding="utf-8") as f:
        for article in articles:
            f.write(json.dumps(article.to_dict(), ensure_ascii=False) + "\n")


def _write_chunks(articles: List[Article], out_path: Path) -> None:
    with out_path.open("w", encoding="utf-8") as f:
        for article in articles:
            chunks = split_text(article.content_text)
            for idx, chunk in enumerate(chunks):
                item = {
                    "article_id": article.id,
                    "chunk_id": f"{article.id}-{idx:04d}",
                    "text": chunk,
                    "source_url": article.source_url,
                    "title": article.title,
                }
                f.write(json.dumps(item, ensure_ascii=False) + "\n")


def _write_tables(articles: List[Article], out_path: Path) -> None:
    with out_path.open("w", encoding="utf-8") as f:
        for article in articles:
            for idx, table in enumerate(article.tables):
                item = {
                    "article_id": article.id,
                    "table_id": f"{article.id}-t{idx:03d}",
                    "source": table.source,
                    "rows": table.rows,
                    "image_path": table.image_path,
                    "note": table.note,
                    "source_url": article.source_url,
                    "title": article.title,
                }
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
