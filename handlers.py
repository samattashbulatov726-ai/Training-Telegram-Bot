import asyncio
import logging
import os

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, FSInputFile, Message

import database
import keyboards
import stats
import texts
import weather

router = Router()

ERROR_TEXT = "Не удалось получить погоду 😔 Попробуй ещё раз чуть позже."
CHART_ERROR_TEXT = "Не удалось построить график 😔 Попробуй ещё раз чуть позже."


async def _current_weather():
    return await asyncio.to_thread(weather.get_current_weather)


async def _days(past_days=0, forecast_days=1):
    return await asyncio.to_thread(weather.get_days, past_days, forecast_days)


@router.message(CommandStart())
async def start(message: Message):
    database.get_or_create_user(message.from_user.id)
    await message.answer(texts.START_TEXT, reply_markup=keyboards.main_keyboard())


@router.message(Command("help"))
async def help_command(message: Message):
    await message.answer(texts.HELP_TEXT)


@router.message(Command("now"))
@router.message(F.text == keyboards.BTN_NOW)
async def now(message: Message):
    try:
        data = await _current_weather()
    except Exception:
        logging.exception("Ошибка запроса погоды")
        await message.answer(ERROR_TEXT)
        return
    await message.answer(texts.current_text(data))


@router.message(Command("today"))
@router.message(F.text == keyboards.BTN_TODAY)
async def today(message: Message):
    try:
        days = await _days(past_days=0, forecast_days=1)
    except Exception:
        logging.exception("Ошибка запроса погоды")
        await message.answer(ERROR_TEXT)
        return
    await message.answer(texts.day_text("Погода на сегодня", days[0]))


@router.message(Command("tomorrow"))
@router.message(F.text == keyboards.BTN_TOMORROW)
async def tomorrow(message: Message):
    try:
        days = await _days(past_days=0, forecast_days=2)
    except Exception:
        logging.exception("Ошибка запроса погоды")
        await message.answer(ERROR_TEXT)
        return
    await message.answer(texts.day_text("Погода на завтра", days[1]))


@router.message(Command("hourly"))
@router.message(F.text == keyboards.BTN_HOURLY)
async def hourly(message: Message):
    try:
        hours = await asyncio.to_thread(weather.get_hourly_today)
    except Exception:
        logging.exception("Ошибка запроса почасового прогноза")
        await message.answer(ERROR_TEXT)
        return
    await message.answer(texts.hourly_text(hours))


@router.message(Command("week"))
@router.message(F.text == keyboards.BTN_WEEK)
async def week(message: Message):
    try:
        days = await _days(past_days=6, forecast_days=1)
    except Exception:
        logging.exception("Ошибка запроса погоды")
        await message.answer(ERROR_TEXT)
        return

    database.save_days(days)
    records = database.get_last_days(7)

    chart_path = None
    try:
        df = await asyncio.to_thread(stats.records_to_df, records)
        caption = await asyncio.to_thread(stats.make_summary, df)
        chart_path = await asyncio.to_thread(stats.make_chart_file, df)
        await message.answer_photo(FSInputFile(chart_path), caption=caption)
    except Exception:
        logging.exception("Ошибка построения статистики")
        await message.answer(CHART_ERROR_TEXT)
    finally:
        if chart_path and os.path.exists(chart_path):
            os.unlink(chart_path)


@router.message(Command("settings"))
@router.message(F.text == keyboards.BTN_SETTINGS)
async def settings(message: Message):
    user = database.get_or_create_user(message.from_user.id)
    await message.answer(
        texts.settings_text(user), reply_markup=keyboards.settings_keyboard(user)
    )


@router.callback_query(F.data.startswith("time:"))
async def change_time(callback: CallbackQuery):
    new_time = callback.data.replace("time:", "")

    user = database.get_or_create_user(callback.from_user.id)
    if user.send_time == new_time:
        await callback.answer("Это время уже выбрано")
        return

    user = database.set_send_time(callback.from_user.id, new_time)
    await callback.message.edit_text(
        texts.settings_text(user), reply_markup=keyboards.settings_keyboard(user)
    )
    await callback.answer("Время рассылки изменено")


@router.callback_query(F.data == "toggle_sub")
async def toggle_sub(callback: CallbackQuery):
    user = database.toggle_subscription(callback.from_user.id)
    await callback.message.edit_text(
        texts.settings_text(user), reply_markup=keyboards.settings_keyboard(user)
    )
    await callback.answer("Готово")
