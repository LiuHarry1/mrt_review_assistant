from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings

import os


BASE_DIR = Path(__file__).resolve().parent
CHECKLIST_PATH = BASE_DIR / "data" / "checklist.json"

DEFAULT_DASHSCOPE_API_KEY = "sk-f256c03643e9491fb1ebc278dd958c2d"
os.environ.setdefault("DASHSCOPE_API_KEY", DEFAULT_DASHSCOPE_API_KEY)


class Settings(BaseSettings):
    dashscope_api_key: Optional[str] = Field(
        default=DEFAULT_DASHSCOPE_API_KEY,
        env="DASHSCOPE_API_KEY",
        description="DashScope API key for invoking Qwen models.",
    )
    dashscope_model: str = Field(
        default="qwen-plus",
        env="DASHSCOPE_MODEL",
        description="Qwen model identifier to use for MRT review.",
    )
    dashscope_api_base: str = Field(
        default="https://dashscope.aliyuncs.com/api/v1",
        env="DASHSCOPE_API_BASE",
        description="DashScope API base URL.",
    )
    request_timeout: int = Field(
        default=30,
        env="REQUEST_TIMEOUT",
        description="Timeout (seconds) for outbound HTTP requests to DashScope.",
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

