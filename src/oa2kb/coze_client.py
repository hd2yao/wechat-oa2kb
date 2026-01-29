import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class CozeConfig:
    api_key: str
    base_url: str = "https://api.coze.cn"


class CozeClient:
    def __init__(self, config: CozeConfig) -> None:
        self.config = config

    @classmethod
    def from_env(cls) -> "CozeClient":
        api_key = os.getenv("COZE_API_KEY", "").strip()
        base_url = os.getenv("COZE_BASE_URL", "https://api.coze.cn").strip()
        if not api_key:
            raise RuntimeError("COZE_API_KEY is missing")
        return cls(CozeConfig(api_key=api_key, base_url=base_url))

    def import_text_dataset(self, jsonl_path: str) -> None:
        raise NotImplementedError("Awaiting Coze dataset import format")

    def import_table_dataset(self, jsonl_path: str) -> None:
        raise NotImplementedError("Awaiting Coze dataset import format")
