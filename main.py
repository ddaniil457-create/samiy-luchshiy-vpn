import os
import sqlite3
import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message, CallbackQuery,
    InlineKeyboardMarkup, InlineKeyboardButton
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

if not TOKEN:
    raise RuntimeError("Не задан BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

db = sqlite3.connect("vpn_shop.db")
db.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT
)
""")
db.commit()


def menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛒 Купить VPN", callback_data="buy")],
        [InlineKeyboardButton(text="🔑 Мои ключи", callback_data="keys")],
        [InlineKeyboardButton(text="🎁 Бесплатный тест", callback_data="test")],
        [InlineKeyboardButton(text="📱 Как подключить", callback_data="help")],
        [InlineKeyboardButton(text="👤 Мой профиль", callback_data="profile")],
        [InlineKeyboardButton(text="💬 Поддержка", callback_data="support")]
    ])


@dp.message(CommandStart())
async def start(message: Message):
    db.execute(
        "INSERT OR REPLACE INTO users VALUES (?, ?)",
        (message.from_user.id, message.from_user.username or "")
    )
    db.commit()

    await message.answer(
        "🛡️ Добро пожаловать в «Самый лучший VPN»!\n\n"
        "Быстрое и удобное подключение к VPN.\n\n"
        "Выбери нужный раздел:",
        reply_markup=menu()
    )


@dp.message(Command("menu"))
async def show_menu(message: Message):
    await message.answer("Главное меню:", reply_markup=menu())


@dp.callback_query(F.data == "buy")
async def buy(call: CallbackQuery):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 месяц", callback_data="tariff_1")],
        [InlineKeyboardButton(text="3 месяца", callback_data="tariff_3")],
        [InlineKeyboardButton(text="6 месяцев", callback_data="tariff_6")],
        [InlineKeyboardButton(text="12 месяцев", callback_data="tariff_12")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back")]
    ])
    await call.message.edit_text(
        "🛒 VPN-ТАРИФЫ\n\n"
        "Выбери срок подписки.\n"
        "Цены и оплату подключим после настройки сервера.",
        reply_markup=keyboard
    )
    await call.answer()


@dp.callback_query(F.data.startswith("tariff_"))
async def tariff(call: CallbackQuery):
    months = call.data.split("_")[1]
    await call.message.edit_text(
        f"📦 Выбран тариф: {months} мес.\n\n"
        "Приём оплаты пока настраивается.\n"
        "Покупка станет доступна после подключения VPN-сервера.",
        reply_markup=menu()
    )
    await call.answer()


@dp.callback_query(F.data == "keys")
async def keys(call: CallbackQuery):
    await call.message.edit_text(
        "🔑 МОИ VPN-КЛЮЧИ\n\n"
        "Пока у тебя нет активных подписок.\n"
        "После подключения сервера здесь будут появляться "
        "твои персональные конфигурации.",
        reply_markup=menu()
    )
    await call.answer()


@dp.callback_query(F.data == "test")
async def test(call: CallbackQuery):
    await call.message.edit_text(
        "🎁 БЕСПЛАТНЫЙ ТЕСТ\n\n"
        "Бесплатный тестовый доступ появится после "
        "подключения собственного VPN-сервера.",
        reply_markup=menu()
    )
    await call.answer()


@dp.callback_query(F.data == "help")
async def help_page(call: CallbackQuery):
    await call.message.edit_text(
        "📱 ПОДКЛЮЧЕНИЕ VPN\n\n"
        "Мы подготовим инструкции для:\n"
        "• Android — Happ и v2rayNG\n"
        "• iPhone — Happ и совместимые клиенты\n"
        "• Windows — v2rayN\n"
        "• macOS — совместимые клиенты\n\n"
        "Инструкции будут доступны после запуска сервиса.",
        reply_markup=menu()
    )
    await call.answer()


@dp.callback_query(F.data == "profile")
async def profile(call: CallbackQuery):
    user = call.from_user
    await call.message.edit_text(
        "👤 МОЙ ПРОФИЛЬ\n\n"
        f"ID: {user.id}\n"
        f"Username: @{user.username or 'не указан'}\n\n"
        "Активных подписок: 0",
        reply_markup=menu()
    )
    await call.answer()


@dp.callback_query(F.data == "support")
async def support(call: CallbackQuery):
    if ADMIN_ID:
        await call.message.answer(
            f"💬 Твой Telegram ID: {call.from_user.id}\n"
            "Напиши администратору, указав этот ID."
        )
    else:
        await call.message.answer(
            "💬 Поддержка пока настраивается. "
            "Попробуй обратиться позже."
        )
    await call.answer()


@dp.callback_query(F.data == "back")
async def back(call: CallbackQuery):
    await call.message.edit_text(
        "🛡️ Главное меню:",
        reply_markup=menu()
    )
    await call.answer()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
