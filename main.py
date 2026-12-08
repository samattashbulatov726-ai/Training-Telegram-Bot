import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from config import BOT_TOKEN
from database import init_db
from handlers import router
from scheduler import start_scheduler

COMMANDS = [
    BotCommand(command="now", description="Погода сейчас"),
    BotCommand(command="today", description="Прогноз на сегодня"),
    BotCommand(command="tomorrow", description="Прогноз на завтра"),
    BotCommand(command="week", description="Статистика за неделю"),
    BotCommand(command="hourly", description="Погода по часам"),
    BotCommand(command="settings", description="Время рассылки"),
    BotCommand(command="help", description="Справка"),
]


async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    if not BOT_TOKEN:
        logging.error("BOT_TOKEN не задан. Заполни файл .env (см. .env.example).")
        sys.exit(1)

    init_db()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    await bot.set_my_commands(COMMANDS)

    start_scheduler(bot)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
