"""Aiogram bot setup: Dispatcher, middleware, router registration."""

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from app.bot.handlers import chat_bridge, common, lead_form
from app.bot.middleware import DatabaseMiddleware
from app.database import async_session


def create_bot() -> Bot:
    from app.config import settings

    return Bot(
        token=settings.TELEGRAM_BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def create_dispatcher() -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())

    db_middleware = DatabaseMiddleware(async_session)
    dp.message.middleware(db_middleware)
    dp.callback_query.middleware(db_middleware)

    dp.include_router(common.router)
    dp.include_router(lead_form.router)
    dp.include_router(chat_bridge.router)

    return dp
