import asyncio
import os
from dataclasses import dataclass

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message
from dotenv import load_dotenv


load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))


class OrderForm(StatesGroup):
    photo = State()
    description = State()
    city = State()
    urgency = State()
    contact = State()


@dataclass
class Order:
    photo_id: str
    description: str
    city: str
    urgency: str
    contact: str


dp = Dispatcher(storage=MemoryStorage())


@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Привет! 👋\n\n"
        "Поможем найти исполнителя для изготовления детали.\n\n"
        "Отправьте фото сломанной детали или детали, которую нужно сделать."
    )
    await state.set_state(OrderForm.photo)


@dp.message(OrderForm.photo, F.photo)
async def get_photo(message: Message, state: FSMContext):
    photo_id = message.photo[-1].file_id
    await state.update_data(photo_id=photo_id)

    await message.answer(
        "Отлично. Теперь опишите задачу:\n\n"
        "Например: сломалась защелка от пылесоса, нужна копия."
    )
    await state.set_state(OrderForm.description)


@dp.message(OrderForm.photo)
async def photo_error(message: Message):
    await message.answer("Пожалуйста, отправьте именно фото детали.")


@dp.message(OrderForm.description)
async def get_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)

    await message.answer("В каком городе вы находитесь?")
    await state.set_state(OrderForm.city)


@dp.message(OrderForm.city)
async def get_city(message: Message, state: FSMContext):
    await state.update_data(city=message.text)

    await message.answer(
        "Насколько срочно нужно?\n\n"
        "Например: сегодня, 2-3 дня, не срочно."
    )
    await state.set_state(OrderForm.urgency)


@dp.message(OrderForm.urgency)
async def get_urgency(message: Message, state: FSMContext):
    await state.update_data(urgency=message.text)

    await message.answer(
        "Оставьте контакт для связи:\n\n"
        "Telegram, телефон или другой удобный способ."
    )
    await state.set_state(OrderForm.contact)


@dp.message(OrderForm.contact)
async def get_contact(message: Message, state: FSMContext, bot: Bot):
    await state.update_data(contact=message.text)
    data = await state.get_data()

    caption = (
        "🆕 Новая заявка\n\n"
        f"Описание: {data['description']}\n"
        f"Город: {data['city']}\n"
        f"Срочность: {data['urgency']}\n"
        f"Контакт: {data['contact']}\n\n"
        f"Telegram user: @{message.from_user.username}\n"
        f"User ID: {message.from_user.id}"
    )

    await bot.send_photo(
        chat_id=ADMIN_ID,
        photo=data["photo_id"],
        caption=caption
    )

    await message.answer(
        "Спасибо! Заявка принята ✅\n\n"
        "Мы посмотрим задачу и напишем вам с примерной стоимостью."
    )

    await state.clear()


async def main():
    print("=== DETALKA BOT STARTING ===")
    print("BOT_TOKEN exists:", bool(BOT_TOKEN))
    print("ADMIN_ID:", ADMIN_ID)

    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN не найден")

    if not ADMIN_ID:
        raise RuntimeError("ADMIN_ID не найден")

    bot = Bot(token=BOT_TOKEN)

    me = await bot.get_me()
    print("BOT USERNAME:", me.username)

    print("START POLLING...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())