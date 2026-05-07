from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.bot.keyboards import project_type_kb
from app.bot.states import LeadForm
from app.config import settings

router = Router(name="common")


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.set_state(LeadForm.project_type)
    await message.answer(
        "Привет! Я помогу оставить заявку Максу.\n\n"
        "Какой тип проекта вас интересует?",
        reply_markup=project_type_kb(),
    )


@router.message(Command("id"))
async def cmd_id(message: Message) -> None:
    uid = message.from_user.id if message.from_user else "unknown"
    is_admin = uid == settings.TELEGRAM_ADMIN_CHAT_ID
    await message.answer(
        f"Твой Telegram user ID: <code>{uid}</code>\n"
        f"TELEGRAM_ADMIN_CHAT_ID в .env: <code>{settings.TELEGRAM_ADMIN_CHAT_ID}</code>\n"
        f"Статус: {'✅ admin' if is_admin else '❌ не admin'}"
    )


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    current = await state.get_state()
    if current is None:
        await message.answer("Нет активного диалога.")
        return
    await state.clear()
    await message.answer("Заявка отменена. Напишите /start, чтобы начать заново.")
