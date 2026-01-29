from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Paths:
    base_dir: Path

    @property
    def data_dir(self) -> Path:
        return self.base_dir / "data"

    @property
    def raw_html_dir(self) -> Path:
        return self.data_dir / "raw" / "html"

    @property
    def processed_dir(self) -> Path:
        return self.data_dir / "processed"

    @property
    def assets_images_dir(self) -> Path:
        return self.data_dir / "assets" / "images"

    @property
    def assets_charts_dir(self) -> Path:
        return self.data_dir / "assets" / "charts"

    @property
    def exports_dir(self) -> Path:
        return self.data_dir / "exports"


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9",
}
