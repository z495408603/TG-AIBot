from __future__ import annotations

from typing import Any

import httpx


class TelegramClient:
    MAX_TEXT_LENGTH = 4000

    def __init__(
        self,
        bot_token: str,
        timeout: float = 60.0,
        proxy_url: str | None = None,
    ) -> None:
        self._base_url = f"https://api.telegram.org/bot{bot_token}"
        # 代理只在显式配置时启用，避免影响已有直连部署。
        self._client = httpx.Client(timeout=timeout, proxy=proxy_url)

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
        self._raise_for_telegram_error(response, "sendMessage")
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
        self._raise_for_telegram_error(response, "editMessageText")
        data = response.json()
        if not data.get("ok"):
            raise RuntimeError(f"Telegram editMessageText 失败: {data}")

    def close(self) -> None:
        self._client.close()

    @staticmethod
    def _raise_for_telegram_error(response: httpx.Response, method_name: str) -> None:
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            details = ""
            try:
                payload = response.json()
                details = f" 响应内容: {payload}"
            except ValueError:
                details = f" 响应文本: {response.text}"
            raise RuntimeError(
                f"Telegram {method_name} 请求失败: HTTP {response.status_code}.{details}"
            ) from exc
