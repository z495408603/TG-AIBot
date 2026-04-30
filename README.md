# TG-BotAI

一个最小可运行的 Telegram AI 机器人项目。

## 功能

- 通过 Telegram Bot API 长轮询接收消息
- 通过 OpenAI Responses API 生成回复
- 支持 `/start` 和 `/reset`
- 按会话保存最近若干轮上下文

## 功能展示

![](docs/images/example.png)

## 环境要求

- Python 3.12+

## 安装

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip
pip install -e .
```

## 配置

复制 `.env.example` 为 `.env`，然后设置这些环境变量：

- `TELEGRAM_BOT_TOKEN`
- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `OPENAI_API_MODE`
- `OPENAI_MODEL`
- `OPENAI_SYSTEM_PROMPT`
- `TELEGRAM_POLL_TIMEOUT`
- `HTTP_TIMEOUT`
- `CHAT_HISTORY_LIMIT`

如果你不想使用 `.env`，也可以直接在 PowerShell 中设置：

```powershell
$env:TELEGRAM_BOT_TOKEN="你的token"
$env:OPENAI_API_KEY="你的key"
$env:OPENAI_BASE_URL="https://你的中转地址/v1"
$env:OPENAI_API_MODE="chat_completions"
$env:OPENAI_MODEL="gpt-4.1-mini"
```

如果你使用的是中转服务，`OPENAI_BASE_URL` 填你自己的兼容接口地址即可。
`OPENAI_API_MODE` 默认建议使用 `chat_completions`，因为大多数中转只兼容这个接口；如果你的服务明确支持 Responses API，再改成 `responses`。

## 启动

```powershell
python -m tg_bot_ai.main
```

## 命令

- `/start`：查看欢迎信息
- `/reset`：清空当前聊天上下文

## 测试

```powershell
python -m unittest discover -s tests -v
```
