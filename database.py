from sqlalchemy import BigInteger, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from config import DATABASE_URL

if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL не задан. Скопируй .env.example в .env и укажи строку подключения."
    )

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
Session = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    send_time: Mapped[str] = mapped_column(default="08:00")
    subscribed: Mapped[bool] = mapped_column(default=True)


class WeatherDay(Base):
    __tablename__ = "weather_days"

    id: Mapped[int] = mapped_column(primary_key=True)
    day: Mapped[str] = mapped_column(unique=True)
    temp_max: Mapped[float]
    temp_min: Mapped[float]
    precipitation: Mapped[float]
    wind_max: Mapped[float]


def init_db():
    Base.metadata.create_all(engine)


# ---------- пользователи ----------

def _get_user(session, tg_id):
    user = session.scalar(select(User).where(User.tg_id == tg_id))
    if user is None:
        user = User(tg_id=tg_id)
        session.add(user)
    return user


def get_or_create_user(tg_id):
    with Session() as session:
        user = _get_user(session, tg_id)
        session.commit()
        return user


def set_send_time(tg_id, send_time):
    with Session() as session:
        user = _get_user(session, tg_id)
        user.send_time = send_time
        session.commit()
        return user


def toggle_subscription(tg_id):
    with Session() as session:
        user = _get_user(session, tg_id)
        user.subscribed = not user.subscribed
        session.commit()
        return user


def get_users_for_time(send_time):
    with Session() as session:
        query = select(User).where(User.subscribed.is_(True), User.send_time == send_time)
        return session.scalars(query).all()


# ---------- история погоды ----------

def save_days(days):
    with Session() as session:
        for d in days:
            row = session.scalar(select(WeatherDay).where(WeatherDay.day == d["date"]))
            if row is None:
                row = WeatherDay(day=d["date"])
                session.add(row)
            row.temp_max = d["temp_max"]
            row.temp_min = d["temp_min"]
            row.precipitation = d["precipitation"]
            row.wind_max = d["wind_max"]
        session.commit()


def get_last_days(count):
    with Session() as session:
        query = select(WeatherDay).order_by(WeatherDay.day.desc()).limit(count)
        rows = session.scalars(query).all()
    return list(reversed(rows))
