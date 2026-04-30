from __future__ import annotations

import logging

from dotenv import load_dotenv

from tg_bot_ai.bot import BotSettings, TelegramAIBot
from tg_bot_ai.config import AppConfig
from tg_bot_ai.openai_client import OpenAIChatClient
from tg_bot_ai.telegram_client import TelegramClient


def main() -> None:
    load_dotenv()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )

    config = AppConfig.from_env()
    transport = TelegramClient(
        bot_token=config.telegram_bot_token,
        timeout=config.http_timeout,
        proxy_url=config.http_proxy_url,
    )
    ai_client = OpenAIChatClient(
        api_key=config.openai_api_key,
        base_url=config.openai_base_url,
        api_mode=config.openai_api_mode,
        model=config.openai_model,
        system_prompt=config.openai_system_prompt,
        proxy_url=config.http_proxy_url,
    )
    bot = TelegramAIBot(
        transport=transport,
        ai_client=ai_client,
        settings=BotSettings(
            poll_timeout=config.telegram_poll_timeout,
            history_limit=config.chat_history_limit,
        ),
    )
    bot.run_forever()


if __name__ == "__main__":
    main()
