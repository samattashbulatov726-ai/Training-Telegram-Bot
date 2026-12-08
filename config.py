import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL")

CITY_NAME = "Уфа"
LATITUDE = 54.74
LONGITUDE = 55.97
TIMEZONE = "Asia/Yekaterinburg"  
