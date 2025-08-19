from datetime import date
from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy import select, delete
from .db import get_session, Habit, HabitDone

router = Router()

@router.message(F.text == "/start")
async def start(message: Message):
    await message.answer("Я Habit Tracker. Команды: /addhabit <название>, /done <название>, /stats")

@router.message(F.text.startswith("/addhabit"))
async def addhabit(message: Message):
    name = message.text.removeprefix('/addhabit').strip()
    if not name:
        await message.answer("Использование: /addhabit Чтение")
        return
    with get_session() as s:
        s.add(Habit(tg_id=message.from_user.id, name=name))
        s.commit()
    await message.answer(f"Добавлена привычка: {name}")

@router.message(F.text.startswith("/done"))
async def done(message: Message):
    name = message.text.removeprefix('/done').strip()
    if not name:
        await message.answer("Использование: /done Чтение")
        return
    with get_session() as s:
        habit = s.execute(select(Habit).where(Habit.tg_id==message.from_user.id, Habit.name==name)).scalar_one_or_none()
        if not habit:
            await message.answer("Такой привычки нет")
            return
        # remove duplicate for today then add
        s.execute(delete(HabitDone).where(HabitDone.habit_id==habit.id, HabitDone.day==date.today()))
        s.add(HabitDone(habit_id=habit.id, day=date.today()))
        s.commit()
    await message.answer(f"Отмечено выполнено: {name}")

@router.message(F.text == "/stats")
async def stats(message: Message):
    with get_session() as s:
        habits = s.execute(select(Habit).where(Habit.tg_id==message.from_user.id)).scalars().all()
        if not habits:
            await message.answer("Нет привычек. Добавьте через /addhabit")
            return
        lines = []
        for h in habits:
            cnt = s.query(HabitDone).filter_by(habit_id=h.id).count()
            lines.append(f"• {h.name}: {cnt}")
        await message.answer("Статистика выполнений:\n" + "\n".join(lines))
