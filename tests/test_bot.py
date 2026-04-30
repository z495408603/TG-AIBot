from __future__ import annotations

import unittest

from tg_bot_ai.bot import BotSettings, TelegramAIBot


class FakeTransport:
    def __init__(self) -> None:
        self.sent_messages: list[tuple[int, str]] = []
        self.closed = False

    def get_updates(self, offset: int | None, timeout: int) -> list[dict]:
        return []

    def send_message(self, chat_id: int, text: str) -> None:
        self.sent_messages.append((chat_id, text))

    def close(self) -> None:
        self.closed = True


class FakeAIClient:
    def __init__(self) -> None:
        self.calls: list[tuple[list[dict[str, str]], str]] = []

    def generate_reply(self, history: list[dict[str, str]], user_text: str) -> str:
        self.calls.append((history, user_text))
        return f"echo:{user_text}"


class TelegramAIBotTests(unittest.TestCase):
    def test_start_command_returns_welcome(self) -> None:
        transport = FakeTransport()
        ai_client = FakeAIClient()
        bot = TelegramAIBot(transport=transport, ai_client=ai_client)

        bot.process_update(
            {"update_id": 1, "message": {"chat": {"id": 1001}, "text": "/start"}}
        )

        self.assertEqual(len(transport.sent_messages), 1)
        self.assertIn("OpenAI 模型", transport.sent_messages[0][1])
        self.assertEqual(ai_client.calls, [])

    def test_reset_clears_history(self) -> None:
        transport = FakeTransport()
        ai_client = FakeAIClient()
        bot = TelegramAIBot(
            transport=transport,
            ai_client=ai_client,
            settings=BotSettings(history_limit=4),
        )

        bot.process_update(
            {"update_id": 1, "message": {"chat": {"id": 1001}, "text": "你好"}}
        )
        bot.process_update(
            {"update_id": 2, "message": {"chat": {"id": 1001}, "text": "/reset"}}
        )
        bot.process_update(
            {"update_id": 3, "message": {"chat": {"id": 1001}, "text": "再次提问"}}
        )

        first_history, first_text = ai_client.calls[0]
        second_history, second_text = ai_client.calls[1]

        self.assertEqual(first_history, [])
        self.assertEqual(first_text, "你好")
        self.assertEqual(second_history, [])
        self.assertEqual(second_text, "再次提问")
        self.assertEqual(transport.sent_messages[1], (1001, "当前会话上下文已清空。"))

    def test_history_is_passed_to_ai(self) -> None:
        transport = FakeTransport()
        ai_client = FakeAIClient()
        bot = TelegramAIBot(
            transport=transport,
            ai_client=ai_client,
            settings=BotSettings(history_limit=4),
        )

        bot.process_update(
            {"update_id": 1, "message": {"chat": {"id": 42}, "text": "第一句"}}
        )
        bot.process_update(
            {"update_id": 2, "message": {"chat": {"id": 42}, "text": "第二句"}}
        )

        history, user_text = ai_client.calls[1]
        self.assertEqual(user_text, "第二句")
        self.assertEqual(
            history,
            [
                {"role": "user", "text": "第一句"},
                {"role": "assistant", "text": "echo:第一句"},
            ],
        )


if __name__ == "__main__":
    unittest.main()
