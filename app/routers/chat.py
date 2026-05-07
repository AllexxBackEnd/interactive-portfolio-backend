import asyncio
import json

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models.chat import ChatMessage, ChatSession
from app.schemas.chat import ChatMessageCreate
from app.services import telegram

router = APIRouter(prefix="/api/chat", tags=["chat"])

# In-memory SSE queues: session_id -> list of queues (one per open browser tab)
_queues: dict[str, list[asyncio.Queue]] = {}  # type: ignore[type-arg]


async def notify_session(session_id: str, data: dict) -> None:
    """Push a reply event to all SSE listeners for this session."""
    for q in _queues.get(session_id, []):
        await q.put(data)


@router.post("/message", status_code=201)
async def send_message(
    payload: ChatMessageCreate,
    db: AsyncSession = Depends(get_session),
) -> dict:
    session_id_str = str(payload.session_id)

    result = await db.execute(
        select(ChatSession).where(ChatSession.id == payload.session_id)
    )
    session = result.scalar_one_or_none()

    if session is None:
        count = await db.scalar(select(func.count(ChatSession.id))) or 0
        session = ChatSession(id=payload.session_id, visitor_num=count + 1)
        db.add(session)
        await db.flush()

    msg = ChatMessage(
        session_id=payload.session_id,
        text=payload.text,
        from_visitor=True,
    )
    db.add(msg)
    await db.flush()

    try:
        tg_text = telegram.format_chat_message(
            session_id_str, payload.text, visitor_num=session.visitor_num
        )
        tg_msg_id = await telegram.send_message(tg_text)
        if tg_msg_id:
            msg.telegram_message_id = tg_msg_id
    except Exception:
        pass

    await db.commit()
    return {"id": str(msg.id)}


@router.get("/stream/{session_id}")
async def stream_replies(session_id: str, request: Request) -> StreamingResponse:
    """SSE endpoint — pushes admin replies to the browser in real time."""
    queue: asyncio.Queue = asyncio.Queue()  # type: ignore[type-arg]
    _queues.setdefault(session_id, []).append(queue)

    async def generator():
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    data = await asyncio.wait_for(queue.get(), timeout=25)
                    yield f"data: {json.dumps(data)}\n\n"
                except asyncio.TimeoutError:
                    yield ": ping\n\n"  # keepalive comment line
        finally:
            listeners = _queues.get(session_id, [])
            if queue in listeners:
                listeners.remove(queue)

    return StreamingResponse(
        generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
