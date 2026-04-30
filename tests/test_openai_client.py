from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest.mock import patch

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
        self.error_to_raise: Exception | None = None

    def create(self, **kwargs):
        if self.error_to_raise is not None:
            raise self.error_to_raise
        self.last_kwargs = kwargs
        return SimpleNamespace(output_text="responses-reply")


class OpenAIChatClientTests(unittest.TestCase):
    def test_constructor_builds_openai_client_with_proxy(self) -> None:
        fake_http_client = object()

        with (
            patch("tg_bot_ai.openai_client.httpx.Client", return_value=fake_http_client) as mock_http_client,
            patch("tg_bot_ai.openai_client.OpenAI") as mock_openai,
        ):
            OpenAIChatClient(
                api_key="key",
                model="model-name",
                system_prompt="system prompt",
                base_url="https://example.com/v1",
                proxy_url="http://127.0.0.1:7897",
            )

        mock_http_client.assert_called_once_with(proxy="http://127.0.0.1:7897")
        mock_openai.assert_called_once_with(
            api_key="key",
            base_url="https://example.com/v1",
            http_client=fake_http_client,
        )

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

    def test_auto_mode_falls_back_when_responses_is_incompatible(self) -> None:
        responses_api = FakeResponsesAPI()
        responses_api.error_to_raise = RuntimeError(
            "Error code: 400 - {'error': {'message': \"Invalid value: 'input_text'. "
            "Supported values are: 'output_text' and 'refusal'.\", "
            "'type': 'invalid_request_error', 'param': 'input[1].content[0]'}}"
        )
        chat_api = FakeChatCompletionsAPI()
        fake_client = SimpleNamespace(
            chat=SimpleNamespace(completions=chat_api),
            responses=responses_api,
        )
        client = OpenAIChatClient(
            api_key="key",
            model="model-name",
            system_prompt="system prompt",
            api_mode="auto",
            client=fake_client,
        )

        reply = client.generate_reply(
            history=[{"role": "assistant", "text": "old reply"}],
            user_text="new question",
        )

        self.assertEqual(reply, "chat-reply")
        self.assertEqual(chat_api.last_kwargs["model"], "model-name")

    def test_responses_mode_falls_back_when_responses_is_incompatible(self) -> None:
        responses_api = FakeResponsesAPI()
        responses_api.error_to_raise = RuntimeError(
            "Error code: 400 - {'error': {'message': \"Invalid value: 'input_text'. "
            "Supported values are: 'output_text' and 'refusal'.\", "
            "'type': 'invalid_request_error', 'param': 'input[1].content[0]'}}"
        )
        chat_api = FakeChatCompletionsAPI()
        fake_client = SimpleNamespace(
            chat=SimpleNamespace(completions=chat_api),
            responses=responses_api,
        )
        client = OpenAIChatClient(
            api_key="key",
            model="model-name",
            system_prompt="system prompt",
            api_mode="responses",
            client=fake_client,
        )

        reply = client.generate_reply(history=[], user_text="new question")

        self.assertEqual(reply, "chat-reply")
        self.assertEqual(
            chat_api.last_kwargs,
            {
                "model": "model-name",
                "messages": [
                    {"role": "system", "content": "system prompt"},
                    {"role": "user", "content": "new question"},
                ],
            },
        )


if __name__ == "__main__":
    unittest.main()
