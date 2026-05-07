import asyncio
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from aiogram.types import Update
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import chat, leads

logger = logging.getLogger(__name__)

_polling_task: asyncio.Task | None = None  # type: ignore[type-arg]

WEBHOOK_PATH = "/api/telegram/webhook"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    global _polling_task

    if settings.TELEGRAM_BOT_TOKEN:
        from app.bot.bot import create_bot, create_dispatcher

        bot = create_bot()
        dp = create_dispatcher()

        if settings.BOT_MODE == "webhook" and settings.WEBHOOK_BASE_URL:
            webhook_url = settings.WEBHOOK_BASE_URL.rstrip("/") + WEBHOOK_PATH
            await bot.set_webhook(webhook_url, drop_pending_updates=True)
            logger.info("Telegram webhook set to %s", webhook_url)
            app.state.bot = bot
            app.state.dp = dp
        else:
            # Polling mode: run in a background task alongside FastAPI
            await bot.delete_webhook(drop_pending_updates=True)

            async def _poll() -> None:
                logger.info("Starting Telegram long-polling")
                await dp.start_polling(bot, handle_signals=False)

            _polling_task = asyncio.create_task(_poll())
            app.state.bot = bot
            app.state.dp = dp

    yield

    if _polling_task and not _polling_task.done():
        _polling_task.cancel()
        try:
            await _polling_task
        except asyncio.CancelledError:
            pass

    if hasattr(app.state, "bot"):
        await app.state.bot.session.close()


app = FastAPI(
    title="Portfolio API",
    version="1.0.0",
    docs_url="/api/docs",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(leads.router)
app.include_router(chat.router)


@app.post(WEBHOOK_PATH, tags=["telegram"])
async def telegram_webhook(request: Request) -> dict:
    """Receive Telegram updates in webhook mode."""
    if not hasattr(request.app.state, "bot"):
        return {"ok": True}

    body = await request.json()
    update = Update.model_validate(body)
    await request.app.state.dp.feed_update(request.app.state.bot, update)
    return {"ok": True}


@app.get("/health", tags=["health"])
async def health() -> dict:
    return {"status": "ok"}
