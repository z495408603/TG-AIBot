from __future__ import annotations

from typing import Iterable

from openai import OpenAI


class OpenAIChatClient:
    def __init__(
        self,
        api_key: str,
        model: str,
        system_prompt: str,
        base_url: str | None = None,
        api_mode: str = "chat_completions",
        client: OpenAI | None = None,
    ) -> None:
        self._model = model
        self._system_prompt = system_prompt
        self._api_mode = api_mode
        self._client = client or OpenAI(api_key=api_key, base_url=base_url)

    def generate_reply(self, history: Iterable[dict[str, str]], user_text: str) -> str:
        if self._api_mode == "responses":
            return self._generate_via_responses(history=history, user_text=user_text)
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
