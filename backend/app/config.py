"""
Centralised configuration loaded once from environment / .env file.
Every other module imports `settings` from here – no scattered os.getenv() calls.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import List, Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent.parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── LLM ──────────────────────────────────────────────
    llm_provider: Literal["groq", "openai"] = "groq"

    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    openai_api_key: str = ""
    openai_model: str = "gpt-4o"

    # ── Tools ────────────────────────────────────────────
    tavily_api_key: str = ""

    # ── Database ─────────────────────────────────────────
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/neuropilot"

    # ── Agent constraints ────────────────────────────────
    agent_max_steps: int = 15
    agent_max_repeats: int = 3

    # ── Server ───────────────────────────────────────────
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: str = '["http://localhost:3000"]'

    @property
    def cors_origin_list(self) -> List[str]:
        return json.loads(self.cors_origins)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
