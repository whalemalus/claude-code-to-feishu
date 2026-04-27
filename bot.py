#!/usr/bin/env python3
"""
Claude Code to Feishu — 把 Claude Code CLI 接入飞书
假设你已经配置好了 Claude Code，本项目只负责桥接飞书。
"""

import json
import logging
import os
import subprocess
import threading
import time
import lark_oapi as lark
from lark_oapi.api.im.v1 import (
    CreateMessageRequest,
    CreateMessageRequestBody,
    CreateMessageReactionRequest,
    CreateMessageReactionRequestBody,
    DeleteMessageReactionRequest,
)

# ============================================================
# 配置（从环境变量读取）
# ============================================================
FEISHU_APP_ID = os.environ["FEISHU_APP_ID"]
FEISHU_APP_SECRET = os.environ["FEISHU_APP_SECRET"]
CLAUDE_USER = os.getenv("CLAUDE_USER", "claude-user")
WORK_DIR = os.getenv("CLAUDE_WORK_DIR", f"/home/{CLAUDE_USER}/Claude Projects")
MAX_TURNS = int(os.getenv("MAX_TURNS", "15"))

# ============================================================
# 日志
# ============================================================
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("claude-code-to-feishu")

# ============================================================
# 飞书客户端
# ============================================================
lark_client = lark.Client.builder() \
    .app_id(FEISHU_APP_ID) \
    .app_secret(FEISHU_APP_SECRET) \
    .log_level(lark.LogLevel.INFO) \
    .build()

# ============================================================
# 消息去重
# ============================================================
processed_messages: dict[str, float] = {}
DEDUP_WINDOW = 60


def is_duplicate(message_id: str) -> bool:
    now = time.time()
    expired = [k for k, v in processed_messages.items() if now - v > DEDUP_WINDOW]
    for k in expired:
        del processed_messages[k]
    if message_id in processed_messages:
        return True
    processed_messages[message_id] = now
    return False


# ============================================================
# 工作目录
# ============================================================
def get_work_dir(chat_id: str) -> str:
    work_dir = os.path.join(WORK_DIR, f"chat_{chat_id[-8:]}")
    os.makedirs(work_dir, exist_ok=True)
    return work_dir


# ============================================================
# 飞书 API
# ============================================================
def send_feishu(chat_id: str, text: str) -> str:
    """发送文本消息"""
    content = json.dumps({"text": text}, ensure_ascii=False)
    req = CreateMessageRequest.builder().receive_id_type("chat_id").request_body(
        CreateMessageRequestBody.builder()
        .receive_id(chat_id)
        .msg_type("text")
        .content(content)
        .build()
    ).build()
    resp = lark_client.im.v1.message.create(req)
    if resp.success():
        return resp.data.message_id
    logger.error(f"发送失败: {resp.code} {resp.msg}")
    return ""


def add_reaction(message_id: str, emoji: str) -> str:
    """添加表情回复"""
    req = CreateMessageReactionRequest.builder().message_id(message_id).request_body(
        CreateMessageReactionRequestBody.builder()
        .reaction_type({"emoji_type": emoji})
        .build()
    ).build()
    resp = lark_client.im.v1.message_reaction.create(req)
    if resp.success():
        return resp.data.reaction_id
    logger.error(f"添加表情失败: {resp.code} {resp.msg}")
    return ""


def remove_reaction(message_id: str, reaction_id: str):
    """删除表情回复"""
    req = DeleteMessageReactionRequest.builder() \
        .message_id(message_id) \
        .reaction_id(reaction_id) \
        .build()
    resp = lark_client.im.v1.message_reaction.delete(req)
    if not resp.success():
        logger.error(f"删除表情失败: {resp.code} {resp.msg}")


# ============================================================
# Claude Code CLI
# ============================================================
def call_claude_code(chat_id: str, user_message: str, user_msg_id: str):
    """调用 Claude Code CLI，流式输出结果"""
    work_dir = get_work_dir(chat_id)
    escaped_msg = user_message.replace("'", "'\\''")

    # Claude Code CLI 命令
    # 从环境变量读取 API 配置（如果有的话）
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    base_url = os.getenv("ANTHROPIC_BASE_URL", "")
    
    env_prefix = ""
    if api_key:
        env_prefix += f"ANTHROPIC_API_KEY='{api_key}' "
    if base_url:
        env_prefix += f"ANTHROPIC_BASE_URL='{base_url}' "
    
    shell_cmd = (
        f"cd '{work_dir}' && "
        f"{env_prefix}"
        f"claude -p '{escaped_msg}' "
        f"--dangerously-skip-permissions "
        f"--output-format stream-json "
        f"--verbose "
        f"--max-turns {MAX_TURNS}"
    )

    # 在用户消息上添加思考表情
    thinking_reaction = add_reaction(user_msg_id, "THINKING")
    tool_steps = []
    step_count = 0
    final_text = ""

    try:
        process = subprocess.Popen(
            ["sudo", "-u", CLAUDE_USER, "bash", "-c", shell_cmd],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1
        )

        for line in process.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue

            etype = event.get("type", "")

            # 解析 assistant 消息（思考 + 工具调用）
            if etype == "assistant":
                msg = event.get("message", {})
                for block in msg.get("content", []):
                    if block.get("type") == "tool_use":
                        step_count += 1
                        tool_name = block.get("name", "")
                        tool_input = block.get("input", {})
                        if tool_name == "Bash":
                            cmd = tool_input.get("command", "")[:80]
                            tool_steps.append(f"⚙️ `{cmd}`")
                            send_feishu(chat_id, f"⚙️ 步骤{step_count}: `{cmd}`")
                        elif tool_name == "Write":
                            fp = os.path.basename(tool_input.get("file_path", ""))
                            tool_steps.append(f"📝 `{fp}`")
                            send_feishu(chat_id, f"📝 步骤{step_count}: 写入 `{fp}`")
                        elif tool_name == "Read":
                            fp = os.path.basename(tool_input.get("file_path", ""))
                            tool_steps.append(f"📖 `{fp}`")
                            send_feishu(chat_id, f"📖 步骤{step_count}: 读取 `{fp}`")
                        elif tool_name == "Edit":
                            fp = os.path.basename(tool_input.get("file_path", ""))
                            tool_steps.append(f"✏️ `{fp}`")
                            send_feishu(chat_id, f"✏️ 步骤{step_count}: 编辑 `{fp}`")
                        else:
                            tool_steps.append(f"🔧 {tool_name}")
                            send_feishu(chat_id, f"🔧 步骤{step_count}: {tool_name}")

            # 最终结果
            elif etype == "result":
                final_text = event.get("result", "")

        process.wait()

        # 删除思考表情，添加完成表情
        if thinking_reaction:
            remove_reaction(user_msg_id, thinking_reaction)
        add_reaction(user_msg_id, "DONE")

        # 发送最终结果
        summary = "✅ 完成"
        if tool_steps:
            summary += f"\n📋 {' → '.join(tool_steps)}"
        if final_text:
            summary += f"\n\n{final_text}"
        send_feishu(chat_id, summary)

    except subprocess.TimeoutExpired:
        process.kill()
        if thinking_reaction:
            remove_reaction(user_msg_id, thinking_reaction)
        add_reaction(user_msg_id, "TIMEOUT")
        send_feishu(chat_id, "⏰ 超时（3分钟）")
    except Exception as e:
        logger.error(f"异常: {e}", exc_info=True)
        if thinking_reaction:
            remove_reaction(user_msg_id, thinking_reaction)
        send_feishu(chat_id, f"❌ 错误: {e}")


# ============================================================
# 飞书消息处理
# ============================================================
def extract_text(content: str) -> str:
    try:
        return json.loads(content).get("text", "").strip()
    except:
        return content.strip()


def handle_message(data: lark.im.v1.P2ImMessageReceiveV1) -> None:
    try:
        msg = data.event.message
        if msg.message_type != "text":
            return

        message_id = msg.message_id
        text = extract_text(msg.content)
        if not text:
            return

        if is_duplicate(message_id):
            logger.info(f"跳过重复: {message_id}")
            return

        chat_id = msg.chat_id
        logger.info(f"收到: {text[:60]}")

        # 特殊命令
        if text in ("/clear", "清除对话"):
            work_dir = get_work_dir(chat_id)
            subprocess.run(["rm", "-rf", work_dir], timeout=5)
            os.makedirs(work_dir, exist_ok=True)
            send_feishu(chat_id, "🔄 已清除")
            return

        if text in ("/help", "帮助"):
            send_feishu(chat_id,
                "🤖 **Claude Code Bot**\n\n"
                "直接发消息即可，支持：\n"
                "• 文件读写\n"
                "• 终端执行\n"
                "• 代码搜索\n"
                "• 项目分析\n\n"
                "命令：\n"
                "• `/clear` 清除对话\n"
                "• `/help` 帮助"
            )
            return

        # 在新线程中处理
        threading.Thread(target=call_claude_code, args=(chat_id, text, message_id)).start()

    except Exception as e:
        logger.error(f"异常: {e}", exc_info=True)


# ============================================================
# 启动
# ============================================================
if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("Claude Code to Feishu 启动中...")
    logger.info(f"  App ID: {FEISHU_APP_ID}")
    logger.info(f"  Claude User: {CLAUDE_USER}")
    logger.info(f"  Work Dir: {WORK_DIR}")
    logger.info("=" * 50)

    os.makedirs(WORK_DIR, exist_ok=True)

    handler = lark.EventDispatcherHandler.builder("", "").register_p2_im_message_receive_v1(handle_message).build()
    ws = lark.ws.Client(FEISHU_APP_ID, FEISHU_APP_SECRET, event_handler=handler, log_level=lark.LogLevel.INFO)
    ws.start()
