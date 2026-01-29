from typing import List


def extract_table_from_image(image_path: str) -> List[List[str]]:
    """
    Strict table reconstruction for chart/table images.
    Requires paddleocr + opencv-python + numpy.
    """
    try:
        from paddleocr import PPStructure  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            "OCR dependencies missing. Install requirements-ocr.txt"
        ) from exc

    engine = PPStructure(show_log=False)
    result = engine(image_path)

    # PPStructure returns multiple elements; we only keep table regions
    rows: List[List[str]] = []
    for block in result:
        if block.get("type") != "table":
            continue
        html = block.get("res", {}).get("html", "")
        # Fallback: parse html table to rows
        rows.extend(_html_table_to_rows(html))

    if not rows:
        raise RuntimeError(f"No table structure detected: {image_path}")

    return rows


def _html_table_to_rows(html: str) -> List[List[str]]:
    try:
        from bs4 import BeautifulSoup
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("beautifulsoup4 is required for table parsing") from exc

    soup = BeautifulSoup(html, "lxml")
    rows: List[List[str]] = []
    for tr in soup.select("tr"):
        cells = tr.find_all(["th", "td"])
        row = [cell.get_text(" ", strip=True) for cell in cells]
        if row:
            rows.append(row)
    return rows
