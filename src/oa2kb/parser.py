import hashlib
from typing import List, Tuple

from bs4 import BeautifulSoup

from .models import Article, ImageAsset, Link, TableData


def make_article_id(url: str) -> str:
    return hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]


def parse_wechat_html(html: str, url: str) -> Article:
    soup = BeautifulSoup(html, "lxml")
    title = _text_or_none(soup.select_one("#activity-name")) or _text_or_none(
        soup.select_one("title")
    ) or ""
    author = _text_or_none(soup.select_one("#js_name")) or _text_or_none(
        soup.select_one("meta[name='author']")
    )
    publish_time = _text_or_none(soup.select_one("#publish_time")) or _meta_value(
        soup, "article:published_time"
    )

    content_node = soup.select_one("#js_content") or soup.body
    content_html = str(content_node) if content_node else ""
    content_text = content_node.get_text("\n", strip=True) if content_node else ""

    images, charts = _extract_images(content_node)
    links = _extract_links(content_node)
    tables = _extract_tables(content_node)

    article = Article(
        id=make_article_id(url),
        title=title,
        author=author,
        publish_time=publish_time,
        source_url=url,
        content_html=content_html,
        content_text=content_text,
        images=images,
        charts=charts,
        links=links,
        tables=tables,
        meta={},
    )
    return article


def _text_or_none(node) -> str:
    if node is None:
        return ""
    if getattr(node, "get", None) and node.get("content"):
        return node.get("content").strip()
    return node.get_text(strip=True)


def _meta_value(soup: BeautifulSoup, prop: str) -> str:
    tag = soup.select_one(f"meta[property='{prop}']")
    if tag and tag.get("content"):
        return tag.get("content").strip()
    return ""


def _normalize_img_url(src: str) -> str:
    if not src:
        return ""
    if src.startswith("//"):
        return "https:" + src
    return src


def _extract_images(node) -> Tuple[List[ImageAsset], List[ImageAsset]]:
    images: List[ImageAsset] = []
    charts: List[ImageAsset] = []
    if node is None:
        return images, charts

    for img in node.select("img"):
        src = img.get("data-src") or img.get("src") or ""
        src = _normalize_img_url(src)
        if not src:
            continue
        alt = (img.get("alt") or "").strip() or None
        width = _safe_int(img.get("width"))
        height = _safe_int(img.get("height"))
        asset = ImageAsset(url=src, alt=alt, width=width, height=height)
        if _is_chart_image(img):
            charts.append(asset)
        else:
            images.append(asset)

    return images, charts


def _is_chart_image(img_tag) -> bool:
    alt = (img_tag.get("alt") or "").strip().lower()
    if any(k in alt for k in ["chart", "figure", "统计", "图表", "曲线", "柱状", "饼图", "折线", "图"]):
        return True
    class_attr = " ".join(img_tag.get("class", [])).lower()
    if "chart" in class_attr or "figure" in class_attr:
        return True
    return False


def _extract_links(node) -> List[Link]:
    links: List[Link] = []
    if node is None:
        return links
    for a in node.select("a[href]"):
        href = (a.get("href") or "").strip()
        if not href or href.startswith("javascript:"):
            continue
        text = a.get_text(strip=True)
        links.append(Link(text=text, url=href))
    return links


def _extract_tables(node) -> List[TableData]:
    tables: List[TableData] = []
    if node is None:
        return tables

    for table in node.select("table"):
        rows: List[List[str]] = []
        for tr in table.select("tr"):
            cells = tr.find_all(["th", "td"])
            row = [cell.get_text(" ", strip=True) for cell in cells]
            if row:
                rows.append(row)
        if rows:
            tables.append(
                TableData(source="html", rows=rows, html=str(table))
            )

    return tables


def _safe_int(val):
    try:
        return int(val)
    except (TypeError, ValueError):
        return None
