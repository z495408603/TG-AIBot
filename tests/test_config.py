from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from tg_bot_ai.config import AppConfig


class AppConfigTests(unittest.TestCase):
    def test_from_env_reads_values(self) -> None:
        env = {
            "TELEGRAM_BOT_TOKEN": "telegram-token",
            "OPENAI_API_KEY": "openai-key",
            "OPENAI_BASE_URL": "https://example.com/v1",
            "HTTP_PROXY_URL": "http://127.0.0.1:7897",
            "OPENAI_API_MODE": "auto",
            "OPENAI_MODEL": "gpt-4.1-mini",
            "OPENAI_SYSTEM_PROMPT": "test prompt",
            "TELEGRAM_POLL_TIMEOUT": "10",
            "HTTP_TIMEOUT": "20",
            "CHAT_HISTORY_LIMIT": "8",
        }
        with patch.dict(os.environ, env, clear=True):
            config = AppConfig.from_env()

        self.assertEqual(config.telegram_bot_token, "telegram-token")
        self.assertEqual(config.openai_api_key, "openai-key")
        self.assertEqual(config.openai_base_url, "https://example.com/v1")
        self.assertEqual(config.http_proxy_url, "http://127.0.0.1:7897")
        self.assertEqual(config.openai_api_mode, "auto")
        self.assertEqual(config.openai_model, "gpt-4.1-mini")
        self.assertEqual(config.openai_system_prompt, "test prompt")
        self.assertEqual(config.telegram_poll_timeout, 10)
        self.assertEqual(config.http_timeout, 20.0)
        self.assertEqual(config.chat_history_limit, 8)

    def test_from_env_rejects_invalid_api_mode(self) -> None:
        env = {
            "TELEGRAM_BOT_TOKEN": "telegram-token",
            "OPENAI_API_KEY": "openai-key",
            "OPENAI_API_MODE": "invalid",
        }
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaises(ValueError) as ctx:
                AppConfig.from_env()

        self.assertIn("OPENAI_API_MODE", str(ctx.exception))

    def test_from_env_raises_when_required_values_missing(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError) as ctx:
                AppConfig.from_env()

        self.assertIn("TELEGRAM_BOT_TOKEN", str(ctx.exception))
        self.assertIn("OPENAI_API_KEY", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
