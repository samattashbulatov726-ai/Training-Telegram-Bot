from datetime import datetime
from zoneinfo import ZoneInfo

from advice import clothes_advice
from config import CITY_NAME, TIMEZONE

START_TEXT = (
    f"Привет! Я бот погоды для города {CITY_NAME} ☀️\n\n"
    "Каждое утро я присылаю сводку на сегодня и подсказываю, что надеть.\n"
    "Время рассылки можно поменять в настройках.\n\n"
    "Пользуйся кнопками внизу или командой /help."
)

HELP_TEXT = (
    "Что я умею:\n\n"
    "/now - погода прямо сейчас\n"
    "/today - прогноз на сегодня и что надеть\n"
    "/tomorrow - прогноз на завтра\n"
    "/week - статистика погоды за неделю с графиком\n"
    "/hourly - погода по часам на сегодня\n"
    "/settings - время утренней рассылки"
)


def format_date(iso_date):
    year, month, day = iso_date.split("-")
    return f"{day}.{month}.{year}"


def format_temp(value):
    return f"{round(value):+d}"


def current_text(w):
    return (
        f"🌡 {CITY_NAME} сейчас: {w['temp']:+.1f}°C, {w['description']}\n"
        f"Ощущается как {w['feels_like']:+.1f}°C\n"
        f"💧 Влажность: {w['humidity']}%\n"
        f"💨 Ветер: {w['wind']:.1f} м/с\n"
        f"🔽 Давление: {w['pressure']} мм рт. ст."
    )


def day_text(title, day):
    advice = clothes_advice(
        day["temp_min"], day["temp_max"], day["precipitation"], day["wind_max"]
    )
    return (
        f"{title} ({format_date(day['date'])}), {CITY_NAME}\n\n"
        f"{day['description'].capitalize()}\n"
        f"🌡 Температура: от {format_temp(day['temp_min'])}° до {format_temp(day['temp_max'])}°C\n"
        f"🌧 Осадки: {day['precipitation']:.1f} мм\n"
        f"💨 Ветер до {day['wind_max']:.0f} м/с\n\n"
        f"👕 Что надеть:\n{advice}"
    )


def hourly_text(hours, step=2):
    """Погода по часам: текущий час и дальше, через step часов."""
    current_hour = datetime.now(ZoneInfo(TIMEZONE)).strftime("%H:00")
    upcoming = [h for h in hours if h["time"][11:16] >= current_hour]

    if not upcoming:
        return f"🕒 {CITY_NAME}: на сегодня часов больше не осталось. Смотри /tomorrow."

    lines = [f"🕒 {CITY_NAME}: погода по часам\n"]
    for h in upcoming[::step]:
        lines.append(
            f"{h['time'][11:16]}  {h['temp']:+.0f}°C, {h['description']}, "
            f"осадки {h['precipitation_probability']}%, ветер {h['wind']:.0f} м/с"
        )
    return "\n".join(lines)


def morning_text(day):
    return "Доброе утро! ☀️\n\n" + day_text("Погода на сегодня", day)


def settings_text(user):
    status = "включена" if user.subscribed else "выключена"
    return (
        "⚙️ Настройки\n\n"
        f"Утренняя рассылка: {status}\n"
        f"Время рассылки: {user.send_time} (по времени Уфы)"
    )
