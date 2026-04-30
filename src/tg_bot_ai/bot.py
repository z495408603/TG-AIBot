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

    def send_message(self, chat_id: int, text: str) -> int:
        ...

    def edit_message(self, chat_id: int, message_id: int, text: str) -> None:
        ...

    def close(self) -> None:
        ...


@dataclass(slots=True)
class BotSettings:
    poll_timeout: int = 30
    history_limit: int = 12
    telegram_message_limit: int = 4000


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

        logger.info("收到消息 chat_id=%s text=%r", chat_id, text)

        if text == "/start":
            self._transport.send_message(chat_id, self._build_welcome_message())
            return

        if text == "/reset":
            self._histories.pop(chat_id, None)
            self._transport.send_message(chat_id, "当前会话上下文已清空。")
            return

        history = list(self._histories.get(chat_id, deque()))
        placeholder_message_id: int | None = None
        try:
            placeholder_message_id = self._transport.send_message(
                chat_id,
                "已收到消息，正在处理中……",
            )
        except Exception:  # pragma: no cover - 避免占位消息失败影响主流程
            logger.exception("发送处理中占位消息失败")

        try:
            reply = self._ai_client.generate_reply(history=history, user_text=text)
        except Exception as exc:  # pragma: no cover - 防止生产轮询中断
            logger.exception("调用 AI 生成回复失败")
            self._send_or_edit_message(
                chat_id=chat_id,
                message_id=placeholder_message_id,
                text=f"处理消息时发生错误：{exc}",
            )
            return

        self._append_history(chat_id, "user", text)
        self._append_history(chat_id, "assistant", reply)
        self._send_or_edit_message(
            chat_id=chat_id,
            message_id=placeholder_message_id,
            text=reply,
        )
        logger.info("回复完成 chat_id=%s", chat_id)

    def _append_history(self, chat_id: int, role: str, text: str) -> None:
        history = self._histories.setdefault(
            chat_id,
            deque(maxlen=self._settings.history_limit),
        )
        history.append({"role": role, "text": text})

    def _send_or_edit_message(
        self,
        chat_id: int,
        message_id: int | None,
        text: str,
    ) -> None:
        chunks = self._split_message(text)
        if not chunks:
            chunks = [" "]

        if message_id is None:
            for chunk in chunks:
                self._transport.send_message(chat_id, chunk)
            return

        try:
            self._transport.edit_message(chat_id, message_id, chunks[0])
        except Exception:  # pragma: no cover - 避免编辑失败后丢失回复
            logger.exception("编辑消息失败，改为发送新消息")
            self._transport.send_message(chat_id, chunks[0])

        for chunk in chunks[1:]:
            self._transport.send_message(chat_id, chunk)

    def _split_message(self, text: str) -> list[str]:
        limit = self._settings.telegram_message_limit
        if len(text) <= limit:
            return [text]

        chunks: list[str] = []
        remaining = text
        while len(remaining) > limit:
            split_at = remaining.rfind("\n", 0, limit)
            if split_at <= 0:
                split_at = limit
            chunks.append(remaining[:split_at].rstrip())
            remaining = remaining[split_at:].lstrip("\n")
        if remaining:
            chunks.append(remaining)
        return chunks

    @staticmethod
    def _build_welcome_message() -> str:
        return (
            "你好，我已经接入 OpenAI 模型。\n"
            "直接发送消息即可开始对话。\n"
            "使用 /reset 可以清空上下文。"
        )
