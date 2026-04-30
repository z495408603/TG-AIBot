from __future__ import annotations

from typing import Any

import httpx


class TelegramClient:
    def __init__(self, bot_token: str, timeout: float = 60.0) -> None:
        self._base_url = f"https://api.telegram.org/bot{bot_token}"
        self._client = httpx.Client(timeout=timeout)

    def get_updates(self, offset: int | None, timeout: int) -> list[dict[str, Any]]:
        payload: dict[str, Any] = {"timeout": timeout}
        if offset is not None:
            payload["offset"] = offset

        response = self._client.post(f"{self._base_url}/getUpdates", json=payload)
        response.raise_for_status()
        data = response.json()
        if not data.get("ok"):
            raise RuntimeError(f"Telegram getUpdates 失败: {data}")
        return data.get("result", [])

    def send_message(self, chat_id: int, text: str) -> int:
        payload = {
            "chat_id": chat_id,
            "text": text,
        }
        response = self._client.post(f"{self._base_url}/sendMessage", json=payload)
        response.raise_for_status()
        data = response.json()
        if not data.get("ok"):
            raise RuntimeError(f"Telegram sendMessage 失败: {data}")
        return data["result"]["message_id"]

    def edit_message(self, chat_id: int, message_id: int, text: str) -> None:
        payload = {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": text,
        }
        response = self._client.post(f"{self._base_url}/editMessageText", json=payload)
        response.raise_for_status()
        data = response.json()
        if not data.get("ok"):
            raise RuntimeError(f"Telegram editMessageText 失败: {data}")

    def close(self) -> None:
        self._client.close()
