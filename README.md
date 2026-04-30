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
- `HTTP_PROXY_URL`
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
$env:HTTP_PROXY_URL="http://127.0.0.1:7897"
$env:OPENAI_API_MODE="auto"
$env:OPENAI_MODEL="gpt-4.1-mini"
```

如果你使用的是中转服务，`OPENAI_BASE_URL` 填你自己的兼容接口地址即可。
如果你需要所有接口都通过本地代理访问，设置 `HTTP_PROXY_URL` 即可，例如 `http://127.0.0.1:7897`。
`OPENAI_API_MODE` 支持 `auto`、`chat_completions`、`responses`。
默认建议使用 `auto`：会优先尝试 `responses`，如果中转不兼容，再自动回退到 `chat_completions`。

## 启动

```powershell
python -m tg_bot_ai.main
```

## Docker 部署

如果你希望用 Docker 部署，可以直接构建并运行容器：

```powershell
docker build -t tg-bot-ai .
docker run -d --name tg-bot-ai --restart unless-stopped --env-file .env tg-bot-ai
```

也可以使用 `docker compose`：

```powershell
docker compose up -d --build
```

说明：

- 当前项目使用 Telegram 长轮询，不需要对外暴露端口。
- 如果 `HTTP_PROXY_URL` 指向宿主机代理，不要在容器里继续写 `http://127.0.0.1:7897`。
- 容器内访问宿主机代理时，建议改成 `http://host.docker.internal:7897`。
- 项目里的 [docker-compose.yml](E:/TG-BotAI/docker-compose.yml) 已经为 Linux 环境加了 `host-gateway` 映射。

例如服务器上代理跑在宿主机 `7897` 端口时，`.env` 推荐这样写：

```env
HTTP_PROXY_URL=http://host.docker.internal:7897
```

## 命令

- `/start`：查看欢迎信息
- `/reset`：清空当前聊天上下文

## 测试

```powershell
python -m unittest discover -s tests -v
```
