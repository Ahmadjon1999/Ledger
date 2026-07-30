import os
import sys
import asyncio
import logging
import django
from environs import Env
from asgiref.sync import sync_to_async
from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

env = Env()
env.read_env()

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django = sys.modules['django']
django.setup()

from users.models import TelegramUser, CustomUser

TOKEN = env.str('BOT_TOKEN')
WEB_APP_URL = env.str('WEB_APP_URL', 'https://maxsulot.uz')

router = Router()

web_app_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📱 Mini App ni ochish",
                web_app=WebAppInfo(url=WEB_APP_URL)
            )
        ]
    ]
)

@router.message(CommandStart())
async def cmd_start(message: types.Message):
    tg_user, created = await sync_to_async(TelegramUser.objects.get_or_create)(
        telegram_id=message.from_user.id,
        defaults={
            "first_name": message.from_user.first_name,
            "username": message.from_user.username
        }
    )

    # CustomUser ni yaratib, TelegramUser bilan bog'laymiz
    user, user_created = await sync_to_async(CustomUser.objects.get_or_create)(
        username=f"tg_{message.from_user.id}",
        defaults={
            "first_name": message.from_user.first_name or "",
            "telegram_account": tg_user,
            "auth_status": CustomUser.AuthStatus.DONE
        }
    )

    # Agar user allaqachon mavjud bo'lsa va telegram_account bog'lanmagan bo'lsa
    if not user_created and not user.telegram_account:
        user.telegram_account = tg_user
        await sync_to_async(user.save)()

    if created:
        await message.answer("Xush kelibsiz! Siz muvaffaqiyatli ro'yxatdan o'tdingiz.", reply_markup=web_app_keyboard)
    else:
        await message.answer("Qaytganingizdan xursandmiz!", reply_markup=web_app_keyboard)

@router.message(Command('help'))
async def cmd_help(message: types.Message):
    help_text = (
        "🤖 **Bot yordam menyusi:**\n\n"
        "/start - Botni ishga tushirish va ro'yxatdan o'tish\n"
        "/help - Yordam olish\n\n"
        "Pastdagi tugma orqali Mini App dan foydalanishingiz mumkin."
    )
    await message.answer(help_text, reply_markup=web_app_keyboard, parse_mode="Markdown")

async def main():
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    print("Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())