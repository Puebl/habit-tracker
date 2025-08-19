from datetime import date
from sqlalchemy import create_engine, Integer, String, Date, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

engine = create_engine("sqlite:///habits.db", echo=False)

class Base(DeclarativeBase):
    pass

class Habit(Base):
    __tablename__ = 'habits'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tg_id: Mapped[int] = mapped_column(Integer, index=True)
    name: Mapped[str] = mapped_column(String(128))

class HabitDone(Base):
    __tablename__ = 'habit_done'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    habit_id: Mapped[int] = mapped_column(ForeignKey('habits.id'))
    day: Mapped[date] = mapped_column(Date)


def init_db():
    Base.metadata.create_all(engine)


def get_session():
    return Session(bind=engine)
