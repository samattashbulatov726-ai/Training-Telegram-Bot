from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

BTN_NOW = "🌡 Сейчас"
BTN_TODAY = "📅 Сегодня"
BTN_TOMORROW = "🌤 Завтра"
BTN_WEEK = "📊 Неделя"
BTN_HOURLY = "🕒 По часам"
BTN_SETTINGS = "⚙️ Настройки"

SEND_TIMES = ["06:00", "07:00", "08:00", "09:00"]


def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_NOW), KeyboardButton(text=BTN_TODAY)],
            [KeyboardButton(text=BTN_TOMORROW), KeyboardButton(text=BTN_WEEK)],
            [KeyboardButton(text=BTN_HOURLY), KeyboardButton(text=BTN_SETTINGS)],
        ],
        resize_keyboard=True,
    )


def settings_keyboard(user):
    time_buttons = []
    for t in SEND_TIMES:
        title = f"✅ {t}" if t == user.send_time else t
        time_buttons.append(InlineKeyboardButton(text=title, callback_data=f"time:{t}"))

    if user.subscribed:
        toggle_text = "🔕 Выключить рассылку"
    else:
        toggle_text = "🔔 Включить рассылку"

    return InlineKeyboardMarkup(inline_keyboard=[
        time_buttons,
        [InlineKeyboardButton(text=toggle_text, callback_data="toggle_sub")],
    ])
