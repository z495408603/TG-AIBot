from __future__ import annotations

import logging
from typing import Iterable

import httpx
from openai import OpenAI


logger = logging.getLogger(__name__)


class OpenAIChatClient:
    def __init__(
        self,
        api_key: str,
        model: str,
        system_prompt: str,
        base_url: str | None = None,
        api_mode: str = "auto",
        proxy_url: str | None = None,
        client: OpenAI | None = None,
    ) -> None:
        self._model = model
        self._system_prompt = system_prompt
        self._api_mode = api_mode
        # OpenAI SDK 底层基于 httpx，这里注入代理客户端以统一出站链路。
        http_client = httpx.Client(proxy=proxy_url) if proxy_url else None
        self._client = client or OpenAI(
            api_key=api_key,
            base_url=base_url,
            http_client=http_client,
        )

    def generate_reply(self, history: Iterable[dict[str, str]], user_text: str) -> str:
        if self._api_mode == "auto":
            try:
                return self._generate_via_responses(history=history, user_text=user_text)
            except Exception as exc:
                if not self._should_fallback_to_chat_completions(exc):
                    raise
                logger.warning("Responses API 不兼容，自动回退到 chat.completions: %s", exc)
                return self._generate_via_chat_completions(history=history, user_text=user_text)

        if self._api_mode == "responses":
            try:
                return self._generate_via_responses(history=history, user_text=user_text)
            except Exception as exc:
                if not self._should_fallback_to_chat_completions(exc):
                    raise
                logger.warning("Responses API 不兼容，已回退到 chat.completions: %s", exc)
                return self._generate_via_chat_completions(history=history, user_text=user_text)

        return self._generate_via_chat_completions(history=history, user_text=user_text)

    def _generate_via_chat_completions(
        self,
        history: Iterable[dict[str, str]],
        user_text: str,
    ) -> str:
        messages = [{"role": "system", "content": self._system_prompt}]
        messages.extend(
            {"role": item["role"], "content": item["text"]}
            for item in history
        )
        messages.append({"role": "user", "content": user_text})

        response = self._client.chat.completions.create(
            model=self._model,
            messages=messages,
        )
        reply = (response.choices[0].message.content or "").strip()
        if not reply:
            raise RuntimeError("OpenAI 未返回有效文本")
        return reply

    def _generate_via_responses(
        self,
        history: Iterable[dict[str, str]],
        user_text: str,
    ) -> str:
        conversation = [
            {
                "role": item["role"],
                "content": [{"type": "input_text", "text": item["text"]}],
            }
            for item in history
        ]
        conversation.append(
            {
                "role": "user",
                "content": [{"type": "input_text", "text": user_text}],
            }
        )

        response = self._client.responses.create(
            model=self._model,
            instructions=self._system_prompt,
            input=conversation,
        )
        reply = (response.output_text or "").strip()
        if not reply:
            raise RuntimeError("OpenAI 未返回有效文本")
        return reply

    @staticmethod
    def _should_fallback_to_chat_completions(exc: Exception) -> bool:
        message = str(exc)
        incompatible_markers = [
            "input_text",
            "Supported values are: 'output_text' and 'refusal'",
            "invalid_request_error",
            "param': 'input[",
        ]
        return any(marker in message for marker in incompatible_markers)
