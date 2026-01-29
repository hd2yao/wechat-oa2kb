import time
from pathlib import Path
from typing import Optional

import requests

from .config import DEFAULT_HEADERS


class FetchError(RuntimeError):
    pass


def fetch_html(url: str, out_path: Optional[Path] = None, timeout: int = 20) -> str:
    try:
        resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
    except requests.RequestException as exc:
        raise FetchError(f"Request failed: {url}") from exc

    if resp.status_code != 200:
        raise FetchError(f"Bad status {resp.status_code} for {url}")

    resp.encoding = resp.apparent_encoding or "utf-8"
    html = resp.text

    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(html, encoding="utf-8")

    time.sleep(0.6)
    return html
