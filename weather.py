import requests

from config import LATITUDE, LONGITUDE, TIMEZONE

URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: "ясно",
    1: "преимущественно ясно",
    2: "переменная облачность",
    3: "пасмурно",
    45: "туман",
    48: "изморозь",
    51: "лёгкая морось",
    53: "морось",
    55: "сильная морось",
    56: "ледяная морось",
    57: "сильная ледяная морось",
    61: "небольшой дождь",
    63: "дождь",
    65: "сильный дождь",
    66: "ледяной дождь",
    67: "сильный ледяной дождь",
    71: "небольшой снег",
    73: "снег",
    75: "сильный снегопад",
    77: "снежная крупа",
    80: "небольшой ливень",
    81: "ливень",
    82: "сильный ливень",
    85: "снегопад",
    86: "сильный снегопад",
    95: "гроза",
    96: "гроза с градом",
    99: "сильная гроза с градом",
}


def describe(code):
    return WEATHER_CODES.get(code, "нет данных")


def _request(params):
    params["latitude"] = LATITUDE
    params["longitude"] = LONGITUDE
    params["timezone"] = TIMEZONE
    params["wind_speed_unit"] = "ms"

    response = requests.get(URL, params=params, timeout=(5, 15))
    response.raise_for_status()
    return response.json()


def get_current_weather():
    data = _request({
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
                   "weather_code,wind_speed_10m,surface_pressure",
    })
    c = data["current"]
    return {
        "temp": c["temperature_2m"],
        "feels_like": c["apparent_temperature"],
        "humidity": c["relative_humidity_2m"],
        "wind": c["wind_speed_10m"],
        "pressure": round(c["surface_pressure"] * 0.75),
        "description": describe(c["weather_code"]),
    }


def get_days(past_days=0, forecast_days=1):
    data = _request({
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,"
                 "wind_speed_10m_max,weather_code",
        "past_days": past_days,
        "forecast_days": forecast_days,
    })
    daily = data["daily"]

    days = []
    for i, day in enumerate(daily["time"]):
        days.append({
            "date": day,
            "temp_max": daily["temperature_2m_max"][i],
            "temp_min": daily["temperature_2m_min"][i],
            "precipitation": daily["precipitation_sum"][i],
            "wind_max": daily["wind_speed_10m_max"][i],
            "description": describe(daily["weather_code"][i]),
        })
    return days


def get_hourly_today():
    """Почасовой прогноз на сегодняшний день."""
    data = _request({
        "hourly": "temperature_2m,precipitation_probability,weather_code,wind_speed_10m",
        "forecast_days": 1,
    })
    hourly = data["hourly"]

    hours = []
    for i, moment in enumerate(hourly["time"]):
        hours.append({
            "time": moment,
            "temp": hourly["temperature_2m"][i],
            "precipitation_probability": hourly["precipitation_probability"][i],
            "wind": hourly["wind_speed_10m"][i],
            "description": describe(hourly["weather_code"][i]),
        })
    return hours
