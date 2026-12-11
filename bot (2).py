from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton
)
import asyncio

TOKEN = "YOU TOKEN"

YOUR_ID = YOU ID

bot = Bot(token=TOKEN)
dp = Dispatcher()

waiting_for_name = set()
waiting_for_phone = {}
waiting_for_task = {}
orders = {}

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📁 Портфолио")],
        [KeyboardButton(text="💼 Заказать проект")],
        [KeyboardButton(text="📞 Связь")],
        [KeyboardButton(text="❌ Отменить заявку")]
    ],
    resize_keyboard=True
)

contact_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(
                text="📱 Отправить номер",
                request_contact=True
            )
        ],
        [
            KeyboardButton(
                text="❌ Отменить заявку"
            )
        ]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)

@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "👋 Привет!\n\n"
        "Меня зовут Владимир.\n"
        "Я занимаюсь разработкой сайтов и Telegram-ботов.\n\n"
        "Выберите нужный пункт меню:",
        reply_markup=menu
    )

@dp.message(Command("id"))
async def show_id(message: Message):
    await message.answer(
        f"Ваш Telegram ID: {message.from_user.id}"
    )

@dp.message()
async def menu_handler(message: Message):

    user_id = message.from_user.id

    if message.text == "❌ Отменить заявку":

        waiting_for_name.discard(user_id)
        waiting_for_phone.pop(user_id, None)
        waiting_for_task.pop(user_id, None)
        orders.pop(user_id, None)

        await message.answer(
            "✅ Заявка отменена.",
            reply_markup=menu
        )
        return

    if message.text == "📁 Портфолио":

        await message.answer(
            "📁 Портфолио\n\n"
            "✅ Сайт по фитнесу и питанию\n"
            "✅ Telegram-бот для приема заявок\n\n"
            "Готов разработать сайт, бота или автоматизацию под ваши задачи."
        )
        return

    if message.text == "📞 Связь":

        await message.answer(
            "Telegram: @Hyk0h"
        )
        return

    if message.text == "💼 Заказать проект":

        waiting_for_name.add(user_id)

        await message.answer(
            "👤 Как вас зовут?"
        )
        return

    if user_id in waiting_for_name:

        waiting_for_name.remove(user_id)

        orders[user_id] = {
            "name": message.text
        }

        waiting_for_phone[user_id] = True

        await message.answer(
            "📞 Отправьте номер телефона кнопкой ниже или введите его вручную:",
            reply_markup=contact_keyboard
        )
        return

    if user_id in waiting_for_phone and message.contact:

        waiting_for_phone.pop(user_id)

        orders[user_id]["contact"] = message.contact.phone_number

        waiting_for_task[user_id] = True

        await message.answer(
            "📝 Опишите вашу задачу:"
        )
        return

    if user_id in waiting_for_phone:

        waiting_for_phone.pop(user_id)

        orders[user_id]["contact"] = message.text

        waiting_for_task[user_id] = True

        await message.answer(
            "📝 Опишите вашу задачу:"
        )
        return

    if user_id in waiting_for_task:

        waiting_for_task.pop(user_id)

        orders[user_id]["task"] = message.text

        username = message.from_user.username

        if username:
            username = f"@{username}"
        else:
            username = "не указан"

        try:
            await bot.send_message(
                YOUR_ID,
                f"""
📩 Новая заявка

👤 Имя:
{orders[user_id]['name']}

📞 Контакт:
{orders[user_id]['contact']}

🔗 Telegram:
{username}

📝 Задача:
{orders[user_id]['task']}
"""
            )

        except Exception as e:
            print("ОШИБКА ОТПРАВКИ:", e)

        await message.answer(
            "✅ Спасибо! Ваша заявка успешно отправлена.",
            reply_markup=menu
        )

        orders.pop(user_id, None)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())