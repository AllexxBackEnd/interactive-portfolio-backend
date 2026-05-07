import asyncio
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session, get_session
from app.models.lead import Lead
from app.schemas.lead import LeadCreate
from app.services import telegram

router = APIRouter(prefix="/api/leads", tags=["leads"])


async def _notify(lead_id: uuid.UUID, text: str) -> None:
    tg_msg_id = await telegram.send_message(text)
    if tg_msg_id:
        async with async_session() as session:
            await session.execute(
                update(Lead).where(Lead.id == lead_id).values(telegram_message_id=tg_msg_id)
            )
            await session.commit()


@router.post("", status_code=201)
async def create_lead(
    payload: LeadCreate,
    db: AsyncSession = Depends(get_session),
) -> dict:
    lead = Lead(**payload.model_dump())
    db.add(lead)
    await db.commit()
    await db.refresh(lead)

    asyncio.create_task(_notify(lead.id, telegram.format_lead(lead)))

    return {"id": str(lead.id)}
