from aiogram.fsm.state import State, StatesGroup


class LeadForm(StatesGroup):
    project_type = State()
    budget = State()
    contact = State()
