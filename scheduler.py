import asyncio
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram.exceptions import TelegramAPIError
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import database
import texts
import weather
from config import TIMEZONE


async def send_morning_weather(bot):
    """Вызывается каждую минуту и рассылает сводку тем, у кого сейчас время рассылки."""
    now = datetime.now(ZoneInfo(TIMEZONE)).strftime("%H:%M")

    users = database.get_users_for_time(now)
    if not users:
        return

    try:
        days = await asyncio.to_thread(weather.get_days, 0, 1)
    except Exception:
        logging.exception("Не удалось получить погоду для рассылки")
        return

    today = days[0]
    database.save_days([today])
    text = texts.morning_text(today)

    for user in users:
        try:
            await bot.send_message(user.tg_id, text)
        except TelegramAPIError:
            logging.exception("Не удалось отправить сообщение %s", user.tg_id)


def start_scheduler(bot):
    scheduler = AsyncIOScheduler(timezone=ZoneInfo(TIMEZONE))
    scheduler.add_job(
        send_morning_weather,
        "cron",
        minute="*",
        args=[bot],
        coalesce=True,          
        misfire_grace_time=30,  
        max_instances=1,      
    )
    scheduler.start()
    return scheduler
