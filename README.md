# Weather Bot — погода в Уфе

Telegram-бот, который каждое утро присылает сводку о погоде в Уфе и советует,
что сегодня надеть. Данные берутся из открытого API [Open-Meteo](https://open-meteo.com/),
история погоды хранится в PostgreSQL, статистика за неделю строится на
`numpy` / `pandas` / `matplotlib`.

## Что умеет

| Команда | Что делает |
|---|---|
| `/start` | Приветствие и меню с кнопками |
| `/now` | Погода прямо сейчас: температура, ощущается как, влажность, ветер, давление |
| `/today` | Прогноз на сегодня + совет, что надеть |
| `/tomorrow` | Прогноз на завтра + совет, что надеть |
| `/week` | Статистика за последние 7 дней: сводка текстом и график температур и осадков |
| `/hourly` | Погода по часам на сегодня: температура, вероятность осадков, ветер |
| `/settings` | Время утренней рассылки (06:00–09:00) и её включение/выключение |
| `/help` | Справка |

Утренняя рассылка приходит каждый день в выбранное пользователем время
по часовому поясу Уфы (`Asia/Yekaterinburg`, UTC+5).

## Стек

- `aiogram` 3 — Telegram-бот
- `requests` — запросы к Open-Meteo
- `SQLAlchemy` 2 + `psycopg` 3 — ORM и PostgreSQL
- `pandas` / `numpy` / `matplotlib` — аналитика и график
- `APScheduler` — планировщик рассылки
- `python-dotenv` — конфигурация из `.env`

## Структура проекта

```
weather_bot/
├── main.py          — точка входа: запуск бота и планировщика
├── config.py        — настройки, координаты Уфы, часовой пояс
├── weather.py       — запросы к Open-Meteo и расшифровка кодов погоды
├── advice.py        — подбор одежды: верх, низ, обувь, аксессуары и советы
├── database.py      — модели User и WeatherDay, работа с PostgreSQL
├── keyboards.py     — кнопки меню и настройки
├── texts.py         — тексты сообщений
├── handlers.py      — обработчики команд и кнопок
├── scheduler.py     — утренняя рассылка
├── stats.py         — сводка за неделю и график
├── requirements.txt
├── .env.example     — шаблон конфигурации
└── .gitignore
```

## Установка

Требуется Python 3.11+ и PostgreSQL.

```powershell
cd weather_bot
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Если `python` и `py` не находятся, установи Python с [python.org](https://www.python.org/downloads/)
и включи галочку «Add python.exe to PATH».

## Настройка

1. Создай базу данных:

   ```powershell
   & "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -c "CREATE DATABASE weather_bot;"
   ```

2. Скопируй `.env.example` в `.env` и заполни:

   ```
   BOT_TOKEN=токен_из_BotFather
   DATABASE_URL=postgresql://postgres:пароль@localhost:5432/weather_bot
   ```

   Спецсимволы в пароле нужно кодировать: `@` → `%40`, `:` → `%3A`, `/` → `%2F`.

3. Токен бота выдаёт [@BotFather](https://t.me/BotFather) по команде `/newbot`.

## Запуск

```powershell
python main.py
```

Таблицы в базе создаются сами при старте (`init_db()`).

