# 🤖 Claude Code to Feishu

> **把你的 Claude Code 接入飞书 —— 5 分钟，零依赖。**

[English](README.en.md) | [中文](README.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-green.svg)](https://www.python.org/)
[![Feishu](https://img.shields.io/badge/Feishu-Bot-00D6B9.svg)](https://open.feishu.cn/)

---

## 💡 这是什么？

你已经配置好了 Claude Code，它在你的终端里跑得很好。

**现在，把它接入飞书。**

```
飞书发消息 → Claude Code 处理 → 结果回传飞书
```

就这么简单。不需要公网 IP，不需要域名，不需要 API 网关。

---

## ✨ 特性

| 特性 | 说明 |
|------|------|
| 🧠 **完整 Claude Code** | 你终端里能做的，飞书里都能做 |
| 📡 **实时反馈** | 实时显示执行步骤（读文件、写代码、跑命令） |
| 😊 **表情状态** | 🤔思考中 → ✅完成 |
| 🔒 **会话隔离** | 每个聊天独立工作目录 |
| 🚀 **零依赖** | 一个 Python 文件 + Systemd |
| 📦 **无 API 网关** | 直接调用 claude CLI，不依赖 AxonHub/OpenRouter |

---

## 🏗️ 架构

```
┌─────────────┐     WebSocket      ┌─────────────┐     CLI      ┌─────────────┐
│   飞书用户   │ ←───────────────→ │  Python Bot  │ ──────────→ │ Claude Code │
│  (手机/PC)   │    实时双向通信     │  (本机运行)   │             │    CLI      │
└─────────────┘                    └─────────────┘             └─────────────┘

Bot 本身不做任何 AI 处理，只是个桥接器。
Claude Code 已经配置好了什么模型，就用什么模型。
```

---

## 🚀 快速开始

### 前置条件

- ✅ Claude Code 已安装并配置好（`claude --version` 能正常输出）
- ✅ 飞书企业自建应用（[创建指南](https://open.feishu.cn/app)）
- ✅ Python 3.10+
- ✅ sudo 权限

### 1. 克隆项目

```bash
git clone https://github.com/whalemalus/claude-code-to-feishu.git
cd claude-code-to-feishu
```

### 2. 配置环境变量

```bash
cp .env.example .env
nano .env
```

填入你的飞书应用凭证：

```env
FEISHU_APP_ID=cli_xxxxxxxxxxxxxxxxx
FEISHU_APP_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 3. 一键部署

```bash
chmod +x setup.sh
./setup.sh
```

### 4. 飞书开发者后台配置

1. **开启机器人能力**：应用功能 → 机器人 → 启用
2. **添加权限**：
   - `im:message` — 发送消息
   - `im:message:send_as_bot` — 以机器人身份发送
   - `im:message.p2p_msg:readonly` — 接收私聊消息
3. **订阅事件**：事件与回调 → `im.message.receive_v1`
4. **发布应用**：版本管理与发布 → 创建版本 → 发布

### 5. 开始使用

在飞书中搜索你的机器人名称，直接发消息！

---

## 💬 使用示例

```
你: 帮我写一个快速排序
Bot: ⚙️ 步骤1: `cat > quicksort.py << 'EOF'...`
Bot: 📝 步骤2: 写入 quicksort.py
Bot: ✅ 完成

def quicksort(arr):
    ...
```

---

## 🔧 配置说明

| 环境变量 | 必填 | 默认值 | 说明 |
|----------|------|--------|------|
| `FEISHU_APP_ID` | ✅ | - | 飞书应用 ID |
| `FEISHU_APP_SECRET` | ✅ | - | 飞书应用密钥 |
| `CLAUDE_USER` | ❌ | `claude-user` | 执行 Claude Code 的用户 |
| `CLAUDE_WORK_DIR` | ❌ | `/home/claude-user/Claude Projects` | 工作目录 |
| `MAX_TURNS` | ❌ | `15` | Claude Code 最大轮数 |

---

## 📋 Bot 命令

| 命令 | 说明 |
|------|------|
| 直接发消息 | 触发 Claude Code |
| `/clear` | 清除会话上下文 |
| `/help` | 查看帮助 |

---

## 🔍 状态指示

| 表情 | 含义 |
|------|------|
| 🤔 | 正在思考/处理 |
| ✅ | 完成 |
| ⏰ | 超时 |
| ❌ | 出错 |

---

## 🛠️ 常用命令

```bash
systemctl status claude-code-to-feishu    # 查看状态
journalctl -u claude-code-to-feishu -f    # 实时日志
systemctl restart claude-code-to-feishu   # 重启
```

---

## ❓ FAQ

### Q: 需要 AxonHub 吗？

**不需要。** 本项目直接调用 `claude` CLI，Claude Code 已经配置好了什么就用什么。

如果你用的是 Anthropic 官方 API，直接可用。
如果你用的是第三方 API（通过 AxonHub/OpenRouter），只要 `claude` 命令能正常工作就行。

### Q: 为什么需要 claude-user？

Claude Code 禁止以 root 运行（安全考虑）。`setup.sh` 会自动创建这个用户。

### Q: 支持群聊吗？

支持。在群里 @机器人 即可触发。

### Q: 回复太慢？

Claude Code 处理复杂任务需要时间。可以：
- 简化任务描述
- 减少 `MAX_TURNS`（默认 15）
- 使用更快的模型

---

## 🤝 贡献

欢迎 Issue 和 PR！

---

## 📄 许可证

MIT License

---

## 🙏 致谢

- [Anthropic](https://www.anthropic.com/) - Claude Code
- [飞书开放平台](https://open.feishu.cn/) - Bot API

---

<div align="center">

**如果对你有帮助，给个 ⭐ 吧！**

</div>
