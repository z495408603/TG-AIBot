from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(slots=True)
class AppConfig:
    telegram_bot_token: str
    openai_api_key: str
    openai_base_url: str | None = None
    http_proxy_url: str | None = None
    openai_api_mode: str = "auto"
    openai_model: str = "gpt-4.1-mini"
    openai_system_prompt: str = (
        "你是一个通过 Telegram 提供帮助的中文 AI 助手，请简洁、准确地回答用户问题。"
    )
    telegram_poll_timeout: int = 30
    http_timeout: float = 60.0
    chat_history_limit: int = 12

    @classmethod
    def from_env(cls) -> "AppConfig":
        telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
        openai_base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
        # 统一代理配置，供 Telegram 和 OpenAI 两侧复用。
        http_proxy_url = os.getenv("HTTP_PROXY_URL", "").strip() or None
        openai_api_mode = os.getenv("OPENAI_API_MODE", "auto").strip()
        openai_model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip()
        openai_system_prompt = os.getenv(
            "OPENAI_SYSTEM_PROMPT",
            "你是一个通过 Telegram 提供帮助的中文 AI 助手，请简洁、准确地回答用户问题。",
        ).strip()
        telegram_poll_timeout = int(os.getenv("TELEGRAM_POLL_TIMEOUT", "30"))
        http_timeout = float(os.getenv("HTTP_TIMEOUT", "60"))
        chat_history_limit = int(os.getenv("CHAT_HISTORY_LIMIT", "12"))

        missing = []
        if not telegram_bot_token:
            missing.append("TELEGRAM_BOT_TOKEN")
        if not openai_api_key:
            missing.append("OPENAI_API_KEY")
        if missing:
            raise ValueError(f"缺少必要环境变量: {', '.join(missing)}")

        if chat_history_limit < 1:
            raise ValueError("CHAT_HISTORY_LIMIT 必须大于 0")
        if openai_api_mode not in {"auto", "chat_completions", "responses"}:
            raise ValueError("OPENAI_API_MODE 只能是 auto、chat_completions 或 responses")

        return cls(
            telegram_bot_token=telegram_bot_token,
            openai_api_key=openai_api_key,
            openai_base_url=openai_base_url,
            http_proxy_url=http_proxy_url,
            openai_api_mode=openai_api_mode,
            openai_model=openai_model,
            openai_system_prompt=openai_system_prompt,
            telegram_poll_timeout=telegram_poll_timeout,
            http_timeout=http_timeout,
            chat_history_limit=chat_history_limit,
        )
