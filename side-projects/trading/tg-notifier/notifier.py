"""
Telegram Bot 通用消息推送模块（零第三方依赖，纯 Python 标准库实现，与交易监控逻辑解耦）。

特性：
- 自动加载同级 .env 与系统环境变量，日志严格脱敏（绝不打印 Token）
- 支持纯文本、HTML、Markdown / MarkdownV2，格式报错自动降级纯文本
- 支持网络异常指数退避重试、429 限流按 retry_after 等待
- 支持多群/频道路由（channel 别名或直接传 chat_id）
- 支持可选代理（Mac 本地走代理，迁 VPS 留空直连）
"""

from __future__ import annotations

import html
import json
import logging
import os
import re
import ssl
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Mapping

TELEGRAM_API_BASE = "https://api.telegram.org"
MAX_MESSAGE_LENGTH = 4096

LEVEL_PREFIX = {
    "info": "ℹ️",
    "signal": "🚀",
    "warning": "⚠️",
    "alert": "🚨",
    "report": "📊",
}


def _load_dotenv(env_path: Path) -> None:
    """轻量加载 .env 文件（不覆盖已存在的系统环境变量）。"""
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if key and key not in os.environ:
            os.environ[key] = value


_load_dotenv(Path(__file__).resolve().parent / ".env")


class _TokenRedactingFilter(logging.Filter):
    """确保任何日志都不会意外泄露 bot token。"""

    _pattern = re.compile(r"(bot\d+:[A-Za-z0-9_-]+)")

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = self._pattern.sub("bot<REDACTED>", record.msg)
        if record.args:
            record.args = tuple(
                self._pattern.sub("bot<REDACTED>", a) if isinstance(a, str) else a
                for a in record.args
            )
        return True


def _get_logger() -> logging.Logger:
    logger = logging.getLogger("tg_notifier")
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        handler.addFilter(_TokenRedactingFilter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


logger = _get_logger()


def _parse_channels(raw: str | None) -> dict[str, str]:
    channels: dict[str, str] = {}
    if not raw:
        return channels
    for item in raw.split(","):
        item = item.strip()
        if not item or ":" not in item:
            continue
        name, chat_id = item.split(":", 1)
        name, chat_id = name.strip(), chat_id.strip()
        if name and chat_id:
            channels[name] = chat_id
    return channels


def _split_text(text: str, limit: int = MAX_MESSAGE_LENGTH) -> list[str]:
    if len(text) <= limit:
        return [text]
    chunks: list[str] = []
    remaining = text
    while len(remaining) > limit:
        split_at = remaining.rfind("\n", 0, limit)
        if split_at <= 0:
            split_at = limit
        chunks.append(remaining[:split_at])
        remaining = remaining[split_at:].lstrip("\n")
    if remaining:
        chunks.append(remaining)
    return chunks


def _build_ssl_context() -> ssl.SSLContext:
    """兼容 macOS Python.org 安装包缺少默认 CA bundle 的情况。"""
    paths = ssl.get_default_verify_paths()
    if paths.cafile or paths.capath:
        return ssl.create_default_context()
    for candidate in ("/etc/ssl/cert.pem", "/opt/homebrew/etc/openssl@3/cert.pem"):
        if os.path.exists(candidate):
            return ssl.create_default_context(cafile=candidate)
    return ssl.create_default_context()


class TelegramNotifier:
    def __init__(
        self,
        bot_token: str | None = None,
        default_chat_id: str | int | None = None,
        channels: Mapping[str, str | int] | None = None,
        proxy: str | None = None,
        timeout: float = 10.0,
        max_retries: int = 3,
    ) -> None:
        self.bot_token = (bot_token or os.getenv("TG_BOT_TOKEN") or "").strip()
        if not self.bot_token or self.bot_token == "YOUR_BOT_TOKEN_HERE":
            raise ValueError(
                "未配置有效的 TG_BOT_TOKEN，请在 tg-notifier/.env 中填入真实 Bot Token。"
            )

        env_chat_id = os.getenv("TG_CHAT_ID", "-5576275112").strip()
        self.default_chat_id = str(default_chat_id if default_chat_id is not None else env_chat_id)

        self.channels: dict[str, str] = _parse_channels(os.getenv("TG_CHANNELS"))
        self.channels.setdefault("main", self.default_chat_id)
        personal_id = os.getenv("TG_PERSONAL_CHAT_ID", "").strip()
        if personal_id:
            self.channels.setdefault("personal", personal_id)
        if channels:
            for k, v in channels.items():
                self.channels[k] = str(v)

        handlers: list[Any] = [urllib.request.HTTPSHandler(context=_build_ssl_context())]
        proxy_url = (proxy if proxy is not None else os.getenv("TG_PROXY", "")).strip()
        if proxy_url:
            handlers.append(urllib.request.ProxyHandler({"http": proxy_url, "https": proxy_url}))
        self._opener = urllib.request.build_opener(*handlers)

        self.timeout = timeout
        self.max_retries = max_retries

    def _endpoint(self, method: str) -> str:
        return f"{TELEGRAM_API_BASE}/bot{self.bot_token}/{method}"

    def resolve_chat_id(self, target: str | int | None = None) -> str:
        if target is None:
            return self.default_chat_id
        target_str = str(target).strip()
        return self.channels.get(target_str, target_str)

    def _request(self, method: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        url = self._endpoint(method)
        last_error: Exception | None = None

        for attempt in range(1, self.max_retries + 1):
            try:
                if payload is None:
                    req = urllib.request.Request(url, method="GET")
                else:
                    body = json.dumps(payload).encode("utf-8")
                    req = urllib.request.Request(
                        url,
                        data=body,
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )

                with self._opener.open(req, timeout=self.timeout) as resp:
                    raw = resp.read().decode("utf-8")
                    data = json.loads(raw) if raw else {}
                    if data.get("ok"):
                        return data
                    error_code = data.get("error_code", resp.status)
                    description = data.get("description", raw[:200])
                    params = data.get("parameters") or {}

            except urllib.error.HTTPError as exc:
                raw = exc.read().decode("utf-8", errors="replace")
                try:
                    data = json.loads(raw) if raw else {}
                except json.JSONDecodeError:
                    data = {}
                error_code = data.get("error_code", exc.code)
                description = data.get("description", raw[:200])
                params = data.get("parameters") or {}

            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_error = exc
                logger.warning(
                    "网络请求失败 (%s)，第 %d/%d 次尝试失败",
                    type(exc).__name__,
                    attempt,
                    self.max_retries,
                )
                if attempt < self.max_retries:
                    time.sleep(min(2 ** (attempt - 1), 8))
                continue

            # 群升级为 Supergroup 时提示新 Chat ID
            if "migrate_to_chat_id" in params:
                new_id = params["migrate_to_chat_id"]
                logger.error("群聊已升级为 Supergroup，请将 TG_CHAT_ID 更新为: %s", new_id)
                raise RuntimeError(f"Group migrated to chat_id={new_id}")

            # 429 限流：按 Telegram 要求等待
            if error_code == 429:
                retry_after = int(params.get("retry_after", 2**attempt))
                logger.warning(
                    "触发 Telegram 限流 (429)，等待 %ss 后重试 (%d/%d)",
                    retry_after,
                    attempt,
                    self.max_retries,
                )
                time.sleep(retry_after)
                continue

            # 4xx（非 429）通常是参数/权限/格式错误，直接抛出
            if 400 <= int(error_code) < 500:
                raise RuntimeError(f"Telegram API {error_code}: {description}")

            # 5xx 服务端异常，指数退避重试
            last_error = RuntimeError(f"Telegram API {error_code}: {description}")
            logger.warning(
                "Telegram 服务端异常 (%s)，第 %d/%d 次尝试失败",
                error_code,
                attempt,
                self.max_retries,
            )
            if attempt < self.max_retries:
                time.sleep(min(2 ** (attempt - 1), 8))

        raise RuntimeError(f"Telegram API 调用失败（已重试 {self.max_retries} 次）: {last_error}")

    def get_me(self) -> dict[str, Any]:
        """验证 Bot 连接与身份。"""
        data = self._request("getMe")
        return data["result"]

    def send_message(
        self,
        text: str,
        target: str | int | None = None,
        parse_mode: str | None = None,
        disable_web_page_preview: bool = True,
        disable_notification: bool = False,
        fallback_plain: bool = True,
    ) -> list[dict[str, Any]]:
        """
        发送消息到指定群聊/私聊。

        Args:
            text: 消息内容（超过 4096 字符自动分段）
            target: chat_id 或频道别名（如 'main' / 'personal'），None 表示默认群聊
            parse_mode: None（纯文本）| 'HTML' | 'Markdown' | 'MarkdownV2'
            disable_web_page_preview: 是否关闭链接预览
            disable_notification: 是否静默推送
            fallback_plain: 当 parse_mode 解析报错时，是否自动降级纯文本重发
        """
        chat_id = self.resolve_chat_id(target)
        results: list[dict[str, Any]] = []

        for chunk in _split_text(text):
            payload: dict[str, Any] = {
                "chat_id": chat_id,
                "text": chunk,
                "disable_web_page_preview": disable_web_page_preview,
                "disable_notification": disable_notification,
            }
            if parse_mode:
                payload["parse_mode"] = parse_mode

            try:
                res = self._request("sendMessage", payload)
            except RuntimeError as exc:
                if parse_mode and fallback_plain and "can't parse entities" in str(exc).lower():
                    logger.warning("消息格式 (%s) 解析失败，自动降级为纯文本重发", parse_mode)
                    payload.pop("parse_mode", None)
                    res = self._request("sendMessage", payload)
                else:
                    raise

            results.append(res["result"])
            logger.info(
                "消息发送成功 | chat_id=%s | message_id=%s",
                chat_id,
                res["result"].get("message_id"),
            )

        return results

    def send_alert(
        self,
        title: str,
        fields: Mapping[str, Any],
        level: str = "signal",
        note: str | None = None,
        target: str | int | None = None,
        disable_notification: bool = False,
    ) -> list[dict[str, Any]]:
        """发送结构化交易提醒（使用 HTML 模式，避免小数点/负号转义问题）。"""
        icon = LEVEL_PREFIX.get(level, "🔔")
        lines = [f"{icon} <b>{html.escape(title)}</b>", ""]
        for key, value in fields.items():
            lines.append(f"• <b>{html.escape(str(key))}</b>: <code>{html.escape(str(value))}</code>")
        if note:
            lines.extend(["", html.escape(note)])
        return self.send_message(
            text="\n".join(lines),
            target=target,
            parse_mode="HTML",
            disable_notification=disable_notification,
        )

    def send_photo(
        self,
        photo_path: str | Path,
        caption: str | None = None,
        target: str | int | None = None,
        parse_mode: str | None = "HTML",
        disable_notification: bool = False,
    ) -> dict[str, Any]:
        """发送本地图片（PNG/JPG）到指定群聊/私聊，纯标准库 multipart/form-data 实现。"""
        import mimetypes
        import uuid

        path = Path(photo_path)
        if not path.is_file():
            raise FileNotFoundError(f"图片不存在: {path}")

        chat_id = self.resolve_chat_id(target)
        boundary = f"----TGPhoto{uuid.uuid4().hex}"
        parts: list[bytes] = []

        def _add_field(name: str, val: str) -> None:
            parts.append(
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                f"{val}\r\n".encode("utf-8")
            )

        _add_field("chat_id", chat_id)
        if caption:
            _add_field("caption", caption[:1024])
            if parse_mode:
                _add_field("parse_mode", parse_mode)
        if disable_notification:
            _add_field("disable_notification", "true")

        mime_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="photo"; filename="{path.name}"\r\n'
            f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8")
            + path.read_bytes()
            + b"\r\n"
        )
        parts.append(f"--{boundary}--\r\n".encode("utf-8"))
        body = b"".join(parts)

        url = self._endpoint("sendPhoto")
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            method="POST",
        )
        with self._opener.open(req, timeout=max(self.timeout, 25.0)) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if not data.get("ok"):
                raise RuntimeError(f"Telegram sendPhoto 失败: {data}")
            logger.info(
                "图片发送成功 | chat_id=%s | file=%s | message_id=%s",
                chat_id,
                path.name,
                data["result"].get("message_id"),
            )
            return data["result"]

    def send_document(
        self,
        file_path: str | Path,
        caption: str | None = None,
        target: str | int | None = None,
        parse_mode: str | None = "HTML",
        disable_notification: bool = False,
    ) -> dict[str, Any]:
        """发送本地文件（如 PDF 研报）到指定群聊/私聊，纯标准库 multipart/form-data 实现。"""
        import mimetypes
        import uuid

        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"文件不存在: {path}")

        chat_id = self.resolve_chat_id(target)
        boundary = f"----TGDoc{uuid.uuid4().hex}"
        parts: list[bytes] = []

        def _add_field(name: str, val: str) -> None:
            parts.append(
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                f"{val}\r\n".encode("utf-8")
            )

        _add_field("chat_id", chat_id)
        if caption:
            _add_field("caption", caption[:1024])
            if parse_mode:
                _add_field("parse_mode", parse_mode)
        if disable_notification:
            _add_field("disable_notification", "true")

        mime_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="document"; filename="{path.name}"\r\n'
            f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8")
            + path.read_bytes()
            + b"\r\n"
        )
        parts.append(f"--{boundary}--\r\n".encode("utf-8"))
        body = b"".join(parts)

        url = self._endpoint("sendDocument")
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            method="POST",
        )
        with self._opener.open(req, timeout=max(self.timeout, 30.0)) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if not data.get("ok"):
                raise RuntimeError(f"Telegram sendDocument 失败: {data}")
            logger.info(
                "文件发送成功 | chat_id=%s | file=%s | message_id=%s",
                chat_id,
                path.name,
                data["result"].get("message_id"),
            )
            return data["result"]


def send_message(
    text: str,
    target: str | int | None = None,
    parse_mode: str | None = None,
) -> list[dict[str, Any]]:
    """便捷单次调用函数（适合快速脚本）。"""
    notifier = TelegramNotifier()
    return notifier.send_message(text=text, target=target, parse_mode=parse_mode)
