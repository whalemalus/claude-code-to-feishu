# 🤖 Claude Code to Feishu

> **Plug Claude Code into Feishu — 5 minutes, zero dependencies.**

[English](README.en.md) | [中文](README.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-green.svg)](https://www.python.org/)
[![Feishu](https://img.shields.io/badge/Feishu-Bot-00D6B9.svg)](https://open.feishu.cn/)

---

## 💡 What is this?

You already have Claude Code configured and running in your terminal.

**Now, plug it into Feishu.**

```
Send message in Feishu → Claude Code processes → Result sent back to Feishu
```

That's it. No public IP, no domain, no API gateway.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🧠 **Full Claude Code** | Everything you can do in the terminal, you can do in Feishu |
| 📡 **Real-time Feedback** | Live execution steps (reading files, writing code, running commands) |
| 😊 **Emoji Status** | 🤔 Thinking → ✅ Done |
| 🔒 **Session Isolation** | Each chat gets its own working directory |
| 🚀 **Zero Dependencies** | One Python file + Systemd |
| 📦 **No API Gateway** | Directly calls `claude` CLI, no AxonHub/OpenRouter needed |

---

## 🏗️ Architecture

```
┌─────────────┐     WebSocket      ┌─────────────┐     CLI      ┌─────────────┐
│  Feishu User │ ←───────────────→ │  Python Bot  │ ──────────→ │ Claude Code │
│  (Mobile/PC) │    Real-time      │  (Local)     │             │    CLI      │
└─────────────┘    Bidirectional    └─────────────┘             └─────────────┘

The bot itself does NO AI processing — it's just a bridge.
Whatever model Claude Code is configured to use, that's what it uses.
```

---

## 🚀 Quick Start

### Prerequisites

- ✅ Claude Code installed and configured (`claude --version` works)
- ✅ Feishu enterprise custom app ([Create Guide](https://open.feishu.cn/app))
- ✅ Python 3.10+
- ✅ sudo access

### 1. Clone the repo

```bash
git clone https://github.com/whalemalus/claude-code-to-feishu.git
cd claude-code-to-feishu
```

### 2. Configure environment variables

```bash
cp .env.example .env
nano .env
```

Fill in your Feishu app credentials:

```env
FEISHU_APP_ID=cli_xxxxxxxxxxxxxxxxx
FEISHU_APP_SECRET=xxxxxx...xxxx
```

### 3. One-click deploy

```bash
chmod +x setup.sh
./setup.sh
```

### 4. Configure Feishu Developer Console

1. **Enable Bot Capability**: App Features → Bot → Enable
2. **Add Permissions**:
   - `im:message` — Send messages
   - `im:message:send_as_bot` — Send as bot
   - `im:message.p2p_msg:readonly` — Receive private messages
3. **Subscribe to Events**: Events & Callbacks → `im.message.receive_v1`
4. **Publish App**: Version Management → Create Version → Publish

### 5. Start using

Search for your bot name in Feishu and send a message!

---

## 💬 Usage Examples

```
You: Write a quicksort in Python
Bot: ⚙️ Step 1: `cat > quicksort.py << 'EOF'...`
Bot: 📝 Step 2: Wrote quicksort.py
Bot: ✅ Done

def quicksort(arr):
    ...
```

---

## 🔧 Configuration

| Environment Variable | Required | Default | Description |
|---------------------|----------|---------|-------------|
| `FEISHU_APP_ID` | ✅ | - | Feishu App ID |
| `FEISHU_APP_SECRET` | ✅ | - | Feishu App Secret |
| `CLAUDE_USER` | ❌ | `claude-user` | User to run Claude Code as |
| `CLAUDE_WORK_DIR` | ❌ | `/home/claude-user/Claude Projects` | Working directory |
| `MAX_TURNS` | ❌ | `15` | Max turns for Claude Code |

---

## 📋 Bot Commands

| Command | Description |
|---------|-------------|
| Send any message | Triggers Claude Code |
| `/clear` | Clear session context |
| `/help` | Show help |

---

## 🔍 Status Indicators

| Emoji | Meaning |
|-------|---------|
| 🤔 | Thinking / Processing |
| ✅ | Done |
| ⏰ | Timeout |
| ❌ | Error |

---

## 🛠️ Common Commands

```bash
systemctl status claude-code-to-feishu    # Check status
journalctl -u claude-code-to-feishu -f    # Live logs
systemctl restart claude-code-to-feishu   # Restart
```

---

## ❓ FAQ

### Q: Do I need AxonHub?

**No.** This project directly calls the `claude` CLI. Whatever Claude Code is configured to use, it uses.

If you're using Anthropic's official API, it just works.
If you're using a third-party API (via AxonHub/OpenRouter), as long as `claude` works in your terminal, this bot works.

### Q: Why do I need claude-user?

Claude Code refuses to run as root (security reasons). `setup.sh` automatically creates this user.

### Q: Does it support group chats?

Yes. Just @mention the bot in a group.

### Q: Responses are too slow?

Claude Code needs time for complex tasks. You can:
- Simplify your task description
- Reduce `MAX_TURNS` (default 15)
- Use a faster model

---

## 🤝 Contributing

Issues and PRs are welcome!

---

## 📄 License

MIT License

---

## 🙏 Acknowledgments

- [Anthropic](https://www.anthropic.com/) - Claude Code
- [Feishu Open Platform](https://open.feishu.cn/) - Bot API

---

<div align="center">

**If this project helps you, give it a ⭐!**

</div>
