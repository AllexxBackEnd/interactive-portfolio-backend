"""Bridge: admin replies to forwarded messages → saved to DB or explained.

Handles two cases:
- Reply to a chat-widget message → saved as ChatMessage(from_visitor=False) for SSE delivery.
- Reply to a lead notification → bot explains it's a form lead (not live chat).
"""

from aiogram import F, Router
from aiogram.types import Message
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.chat import ChatMessage
from app.models.lead import Lead
from app.routers.chat import notify_session

router = Router(name="chat_bridge")


@router.message(F.reply_to_message)
async def on_admin_reply(message: Message, db: AsyncSession) -> None:
    if message.from_user is None or message.from_user.id != settings.TELEGRAM_ADMIN_CHAT_ID:
        return

    reply_to_id: int = message.reply_to_message.message_id  # type: ignore[union-attr]
    text = (message.text or message.caption or "").strip()
    if not text:
        return

    # Check if this is a chat-widget message
    result = await db.execute(
        select(ChatMessage).where(ChatMessage.telegram_message_id == reply_to_id)
    )
    chat_msg = result.scalar_one_or_none()

    if chat_msg is not None:
        reply = ChatMessage(
            session_id=chat_msg.session_id,
            text=text,
            from_visitor=False,
            telegram_message_id=message.message_id,
        )
        db.add(reply)
        await db.commit()
        await notify_session(str(chat_msg.session_id), {"id": str(reply.id), "text": text, "from_visitor": False})
        await message.reply("✅ Ответ отправлен посетителю.")
        return

    # Check if this is a lead notification
    lead_result = await db.execute(
        select(Lead).where(Lead.telegram_message_id == reply_to_id)
    )
    lead = lead_result.scalar_one_or_none()

    if lead is not None:
        contact = lead.contact or "контакт не указан"
        await message.reply(
            f"📋 Это заявка с сайта — ответ через бота не отправляется.\n\n"
            f"Свяжитесь напрямую:\n{contact}"
        )
        return

    await message.reply("⚠️ Сообщение не найдено в БД.")
