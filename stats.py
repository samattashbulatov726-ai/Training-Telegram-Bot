import os
import tempfile

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  
import numpy as np  
import pandas as pd  

from config import CITY_NAME 


def records_to_df(records):
    labels = []
    for record in records:
        day = record.day.isoformat() if hasattr(record.day, "isoformat") else str(record.day)
        _, month, day_number = day.split("-")
        labels.append(f"{day_number}.{month}")

    df = pd.DataFrame({
        "date": labels,
        "temp_max": [r.temp_max for r in records],
        "temp_min": [r.temp_min for r in records],
        "precipitation": [r.precipitation for r in records],
        "wind_max": [r.wind_max for r in records],
    })
    df["temp_avg"] = (df["temp_max"] + df["temp_min"]) / 2
    return df


def make_summary(df):
    if df.empty:
        return f"📊 {CITY_NAME}: данных за последнюю неделю пока нет."

    temp_max = np.array(df["temp_max"])
    temp_min = np.array(df["temp_min"])
    temp_avg = np.array(df["temp_avg"])

    hottest = temp_max.argmax()
    coldest = temp_min.argmin()
    rainy_days = int((df["precipitation"] >= 1).sum())

    change = temp_avg[-3:].mean() - temp_avg[:3].mean()
    if change > 1:
        trend = "теплеет 📈"
    elif change < -1:
        trend = "холодает 📉"
    else:
        trend = "без больших изменений"

    return (
        f"📊 {CITY_NAME}: погода за последние {len(df)} дн.\n\n"
        f"Средняя температура: {df['temp_avg'].mean():+.1f}°C\n"
        f"Самый тёплый день: {df.loc[hottest, 'date']} ({temp_max[hottest]:+.1f}°C)\n"
        f"Самый холодный день: {df.loc[coldest, 'date']} ({temp_min[coldest]:+.1f}°C)\n"
        f"Осадки: {df['precipitation'].sum():.1f} мм, дней с осадками: {rainy_days}\n"
        f"Тенденция: {trend}"
    )


def make_chart(df, filename):
    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    try:
        ax[0].plot(df["date"], df["temp_max"], marker="o", color="tab:red", label="Максимум, °C")
        ax[0].plot(df["date"], df["temp_min"], marker="o", color="tab:blue", label="Минимум, °C")
        ax[0].set_title(f"Температура, {CITY_NAME}")
        ax[0].set_xlabel("Дата")
        ax[0].set_ylabel("Температура, °C")
        ax[0].grid(alpha=0.3)
        ax[0].legend()

        ax[1].bar(df["date"], df["precipitation"], color="tab:cyan")
        ax[1].set_title("Осадки")
        ax[1].set_xlabel("Дата")
        ax[1].set_ylabel("Осадки, мм")
        ax[1].grid(axis="y", alpha=0.3)

        fig.tight_layout()
        fig.savefig(filename, dpi=120, bbox_inches="tight")
    finally:
        plt.close(fig)
    return filename


def make_chart_file(df):
    fd, path = tempfile.mkstemp(suffix=".png", prefix="weather_week_")
    os.close(fd)
    return make_chart(df, path)