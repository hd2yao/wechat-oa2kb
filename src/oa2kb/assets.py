import hashlib
from pathlib import Path
from typing import Optional

import requests

from .config import DEFAULT_HEADERS


def _hash_name(url: str) -> str:
    return hashlib.sha1(url.encode("utf-8")).hexdigest()


def download_asset(url: str, out_dir: Path, name_hint: Optional[str] = None) -> str:
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = _guess_suffix(url)
    name = name_hint or _hash_name(url)
    filename = f"{name}{suffix}"
    out_path = out_dir / filename

    if out_path.exists() and out_path.stat().st_size > 0:
        return str(out_path)

    resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=30)
    if resp.status_code != 200:
        raise RuntimeError(f"Failed to download asset: {url}")

    out_path.write_bytes(resp.content)
    return str(out_path)


def _guess_suffix(url: str) -> str:
    lower = url.lower()
    for ext in [".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"]:
        if ext in lower:
            return ext
    return ".bin"
