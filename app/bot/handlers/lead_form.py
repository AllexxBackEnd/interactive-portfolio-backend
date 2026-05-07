"""FSM handlers for the lead intake dialog: project type → budget → contact."""

import uuid

from aiogram import Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.keyboards import BudgetCD, ProjectTypeCD, budget_kb
from app.bot.states import LeadForm
from app.models.lead import Lead
from app.services.telegram import format_lead, send_message

router = Router(name="lead_form")


@router.callback_query(LeadForm.project_type, ProjectTypeCD.filter())
async def on_project_type(
    query: CallbackQuery,
    callback_data: ProjectTypeCD,
    state: FSMContext,
) -> None:
    await state.update_data(project_type=callback_data.value)
    await state.set_state(LeadForm.budget)
    await query.message.edit_text(  # type: ignore[union-attr]
        "Отлично! Какой примерный бюджет?",
        reply_markup=budget_kb(),
    )
    await query.answer()


@router.callback_query(LeadForm.budget, BudgetCD.filter())
async def on_budget(
    query: CallbackQuery,
    callback_data: BudgetCD,
    state: FSMContext,
) -> None:
    await state.update_data(budget=callback_data.value)
    await state.set_state(LeadForm.contact)
    await query.message.edit_text(  # type: ignore[union-attr]
        "Последний шаг — оставьте контакт (телефон, email или @username), "
        "и Макс свяжется с вами."
    )
    await query.answer()


@router.message(LeadForm.contact)
async def on_contact(
    message: Message,
    state: FSMContext,
    db: AsyncSession,
) -> None:
    data = await state.get_data()
    await state.clear()

    lead = Lead(
        id=uuid.uuid4(),
        source="telegram-bot",
        contact=message.text,
        project_type=data.get("project_type"),
        budget=data.get("budget"),
    )
    db.add(lead)
    await db.commit()
    await db.refresh(lead)

    await send_message(format_lead(lead))

    await message.answer(
        "Заявка принята! Макс скоро напишет вам.\n"
        "Пока можете посмотреть портфолио на сайте."
    )
