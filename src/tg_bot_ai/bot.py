from __future__ import annotations

import logging
from collections import deque
from dataclasses import dataclass
from typing import Protocol


logger = logging.getLogger(__name__)


class AIClient(Protocol):
    def generate_reply(self, history: list[dict[str, str]], user_text: str) -> str:
        ...


class BotTransport(Protocol):
    def get_updates(self, offset: int | None, timeout: int) -> list[dict]:
        ...

    def send_message(self, chat_id: int, text: str) -> None:
        ...

    def close(self) -> None:
        ...


@dataclass(slots=True)
class BotSettings:
    poll_timeout: int = 30
    history_limit: int = 12


class TelegramAIBot:
    def __init__(
        self,
        transport: BotTransport,
        ai_client: AIClient,
        settings: BotSettings | None = None,
    ) -> None:
        self._transport = transport
        self._ai_client = ai_client
        self._settings = settings or BotSettings()
        self._histories: dict[int, deque[dict[str, str]]] = {}

    def run_forever(self) -> None:
        offset: int | None = None
        logger.info("Bot 已启动，开始轮询 Telegram 更新")
        try:
            while True:
                updates = self._transport.get_updates(
                    offset=offset,
                    timeout=self._settings.poll_timeout,
                )
                for update in updates:
                    offset = update["update_id"] + 1
                    self.process_update(update)
        finally:
            self._transport.close()

    def process_update(self, update: dict) -> None:
        message = update.get("message")
        if not message:
            return

        text = (message.get("text") or "").strip()
        chat = message.get("chat") or {}
        chat_id = chat.get("id")
        if not text or chat_id is None:
            return

        if text == "/start":
            self._transport.send_message(chat_id, self._build_welcome_message())
            return

        if text == "/reset":
            self._histories.pop(chat_id, None)
            self._transport.send_message(chat_id, "当前会话上下文已清空。")
            return

        history = list(self._histories.get(chat_id, deque()))
        try:
            reply = self._ai_client.generate_reply(history=history, user_text=text)
        except Exception as exc:  # pragma: no cover - 防止生产轮询中断
            logger.exception("调用 AI 生成回复失败")
            self._transport.send_message(
                chat_id,
                f"处理消息时发生错误：{exc}",
            )
            return

        self._append_history(chat_id, "user", text)
        self._append_history(chat_id, "assistant", reply)
        self._transport.send_message(chat_id, reply)

    def _append_history(self, chat_id: int, role: str, text: str) -> None:
        history = self._histories.setdefault(
            chat_id,
            deque(maxlen=self._settings.history_limit),
        )
        history.append({"role": role, "text": text})

    @staticmethod
    def _build_welcome_message() -> str:
        return (
            "你好，我已经接入 OpenAI 模型。\n"
            "直接发送消息即可开始对话。\n"
            "使用 /reset 可以清空上下文。"
        )
