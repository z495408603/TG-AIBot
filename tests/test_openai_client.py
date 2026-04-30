from __future__ import annotations

import unittest
from types import SimpleNamespace

from tg_bot_ai.openai_client import OpenAIChatClient


class FakeChatCompletionsAPI:
    def __init__(self) -> None:
        self.last_kwargs: dict | None = None

    def create(self, **kwargs):
        self.last_kwargs = kwargs
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content="chat-reply"),
                )
            ]
        )


class FakeResponsesAPI:
    def __init__(self) -> None:
        self.last_kwargs: dict | None = None

    def create(self, **kwargs):
        self.last_kwargs = kwargs
        return SimpleNamespace(output_text="responses-reply")


class OpenAIChatClientTests(unittest.TestCase):
    def test_chat_completions_mode_builds_messages(self) -> None:
        chat_api = FakeChatCompletionsAPI()
        fake_client = SimpleNamespace(
            chat=SimpleNamespace(completions=chat_api),
            responses=SimpleNamespace(create=lambda **kwargs: None),
        )
        client = OpenAIChatClient(
            api_key="key",
            model="model-name",
            system_prompt="system prompt",
            api_mode="chat_completions",
            client=fake_client,
        )

        reply = client.generate_reply(
            history=[{"role": "assistant", "text": "old reply"}],
            user_text="new question",
        )

        self.assertEqual(reply, "chat-reply")
        self.assertEqual(
            chat_api.last_kwargs,
            {
                "model": "model-name",
                "messages": [
                    {"role": "system", "content": "system prompt"},
                    {"role": "assistant", "content": "old reply"},
                    {"role": "user", "content": "new question"},
                ],
            },
        )

    def test_responses_mode_builds_input_items(self) -> None:
        responses_api = FakeResponsesAPI()
        fake_client = SimpleNamespace(
            chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kwargs: None)),
            responses=responses_api,
        )
        client = OpenAIChatClient(
            api_key="key",
            model="model-name",
            system_prompt="system prompt",
            api_mode="responses",
            client=fake_client,
        )

        reply = client.generate_reply(
            history=[{"role": "assistant", "text": "old reply"}],
            user_text="new question",
        )

        self.assertEqual(reply, "responses-reply")
        self.assertEqual(
            responses_api.last_kwargs,
            {
                "model": "model-name",
                "instructions": "system prompt",
                "input": [
                    {
                        "role": "assistant",
                        "content": [{"type": "input_text", "text": "old reply"}],
                    },
                    {
                        "role": "user",
                        "content": [{"type": "input_text", "text": "new question"}],
                    },
                ],
            },
        )


if __name__ == "__main__":
    unittest.main()
