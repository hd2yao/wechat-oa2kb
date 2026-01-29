import html as html_lib
import json
import re
from typing import Dict, List, Optional

import requests

from .config import DEFAULT_HEADERS


def fetch_home_html(
    biz: str,
    cookie: str,
    user_agent: Optional[str] = None,
    timeout: int = 20,
) -> str:
    headers = dict(DEFAULT_HEADERS)
    if user_agent:
        headers["User-Agent"] = user_agent
    headers["Cookie"] = cookie

    url = f"https://mp.weixin.qq.com/mp/profile_ext?action=home&__biz={biz}"
    resp = requests.get(url, headers=headers, timeout=timeout)
    if resp.status_code != 200:
        raise RuntimeError(f"history home failed: {resp.status_code}")
    resp.encoding = resp.apparent_encoding or "utf-8"
    return resp.text


def parse_msg_list(html: str) -> List[Dict[str, str]]:
    msg_json = _extract_msg_list_json(html)
    if not msg_json:
        return []

    try:
        payload = json.loads(msg_json)
    except json.JSONDecodeError:
        payload = json.loads(html_lib.unescape(msg_json))

    return _extract_articles(payload)


def _extract_msg_list_json(html: str) -> str:
    # Typical pattern: var msg_list = '...';
    m = re.search(r"msg_list\s*=\s*'([^']+)'", html)
    if m:
        return m.group(1)
    m = re.search(r"msg_list\s*=\s*\"([^\"]+)\"", html)
    if m:
        return m.group(1)
    return ""


def _extract_articles(payload: Dict) -> List[Dict[str, str]]:
    articles: List[Dict[str, str]] = []
    app_msg_list = payload.get("app_msg_list", [])
    for item in app_msg_list:
        articles.extend(_normalize_msg_item(item))
    return articles


def _normalize_msg_item(item: Dict) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    url = item.get("url")
    if url:
        rows.append({
            "title": item.get("title", ""),
            "author": item.get("author", ""),
            "url": url,
        })
    for sub in item.get("multi_app_msg_item_list", []):
        url = sub.get("url")
        if not url:
            continue
        rows.append({
            "title": sub.get("title", ""),
            "author": sub.get("author", ""),
            "url": url,
        })
    return rows
