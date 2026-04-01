import asyncio
from aiogram import Bot
from app.config import settings


async def _send_message_async(chat_id: str, text: str):
    bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
    try:
        await bot.send_message(chat_id=chat_id, text=text)
    finally:
        await bot.session.close()


def send_message_sync(chat_id: str, text: str):
    asyncio.run(_send_message_async(chat_id, text))
