"""Thin Telegram Bot API client used for admin notifications.

Phase 5 will replace this with full Aiogram 3 integration.
"""

import httpx

from app.config import settings
from app.models.lead import Lead

_API = "https://api.telegram.org/bot{token}/{method}"


def _url(method: str) -> str:
    return _API.format(token=settings.TELEGRAM_BOT_TOKEN, method=method)


async def send_message(text: str, chat_id: int | None = None) -> int | None:
    """Send a message to the admin chat. Returns telegram message_id or None."""
    if not settings.TELEGRAM_BOT_TOKEN or not settings.TELEGRAM_ADMIN_CHAT_ID:
        return None

    target = chat_id or settings.TELEGRAM_ADMIN_CHAT_ID
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(
            _url("sendMessage"),
            json={"chat_id": target, "text": text, "parse_mode": "HTML"},
        )
    if resp.is_success:
        return resp.json().get("result", {}).get("message_id")
    return None


def format_lead(lead: Lead) -> str:
    """Format a Lead record into a Telegram HTML message."""
    source_labels = {"quiz": "Квиз", "form": "Форма", "calculator": "Калькулятор", "similar": "Хочу похожее"}
    lines = [f"<b>📋 Новая заявка — {source_labels.get(lead.source, lead.source)}</b>"]

    if lead.name:
        lines.append(f"👤 {lead.name}")
    if lead.contact:
        lines.append(f"📞 {lead.contact}")
    if lead.project_type:
        lines.append(f"🏗 Тип: {lead.project_type}")
    if lead.budget:
        lines.append(f"💰 Бюджет: {lead.budget}")
    if lead.deadline:
        lines.append(f"⏱ Срок: {lead.deadline}")
    if lead.description:
        lines.append(f"\n📝 Задача:\n{lead.description}")
    if lead.calculator_config:
        lines.append(f"\n🧮 Конфигуратор:\n{lead.calculator_config}")

    return "\n".join(lines)


def format_chat_message(session_id: str, text: str, visitor_num: int | None = None) -> str:
    label = f"Посетитель #{visitor_num}" if visitor_num else f"<code>{session_id[:8]}…</code>"
    return f"💬 <b>Чат-виджет</b> — {label}\n\n{text}\n\n<i>Ответьте на это сообщение чтобы отправить ответ посетителю.</i>"
