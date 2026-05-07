from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


class ProjectTypeCD(CallbackData, prefix="pt"):
    value: str


class BudgetCD(CallbackData, prefix="bg"):
    value: str


_PROJECT_TYPES = [
    ("Сайт / лендинг", "website"),
    ("Интернет-магазин", "shop"),
    ("Телеграм-бот", "telegram-bot"),
    ("Веб-приложение", "webapp"),
    ("Другое", "other"),
]

_BUDGETS = [
    ("До 30 000 ₽", "lt30k"),
    ("30 000 – 80 000 ₽", "30k-80k"),
    ("80 000 – 150 000 ₽", "80k-150k"),
    ("От 150 000 ₽", "gt150k"),
    ("Обсудим", "discuss"),
]


def project_type_kb() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=label, callback_data=ProjectTypeCD(value=val).pack())]
        for label, val in _PROJECT_TYPES
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def budget_kb() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=label, callback_data=BudgetCD(value=val).pack())]
        for label, val in _BUDGETS
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)
