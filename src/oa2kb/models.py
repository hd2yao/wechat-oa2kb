from dataclasses import dataclass, asdict, field
from typing import List, Optional, Dict, Any


@dataclass
class ImageAsset:
    url: str
    local_path: Optional[str] = None
    alt: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None


@dataclass
class Link:
    text: str
    url: str


@dataclass
class TableData:
    source: str  # html | image
    rows: List[List[str]]
    html: Optional[str] = None
    image_path: Optional[str] = None
    note: Optional[str] = None


@dataclass
class Article:
    id: str
    title: str
    author: Optional[str]
    publish_time: Optional[str]
    source_url: str
    content_html: str
    content_text: str
    images: List[ImageAsset] = field(default_factory=list)
    charts: List[ImageAsset] = field(default_factory=list)
    links: List[Link] = field(default_factory=list)
    tables: List[TableData] = field(default_factory=list)
    meta: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        def _convert(obj):
            if hasattr(obj, "__dataclass_fields__"):
                return asdict(obj)
            return obj

        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "publish_time": self.publish_time,
            "source_url": self.source_url,
            "content_html": self.content_html,
            "content_text": self.content_text,
            "images": [_convert(i) for i in self.images],
            "charts": [_convert(c) for c in self.charts],
            "links": [_convert(l) for l in self.links],
            "tables": [_convert(t) for t in self.tables],
            "meta": self.meta,
        }
