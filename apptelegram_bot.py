import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from app import models
from app.config import settings
from app.database import SessionLocal
from app.services.crm_service import CRMService


bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
dp = Dispatcher()


def parse_start_payload(text: str | None) -> int | None:
    if not text:
        return None
    parts = text.split(maxsplit=1)
    if len(parts) < 2:
        return None
    payload = parts[1].strip()
    if payload.startswith("site_"):
        try:
            return int(payload.replace("site_", "", 1))
        except ValueError:
            return None
    return None


def parse_application(text: str):
    parts = [part.strip() for part in text.split(";")]
    if len(parts) < 4:
        return None
    full_name, phone, city, interests = parts[:4]
    return {
        "full_name": full_name,
        "phone": phone,
        "city": city,
        "interests": interests,
    }


@dp.message(CommandStart())
async def cmd_start(message: Message):
    db = SessionLocal()
    try:
        telegram_user = message.from_user
        linked_applicant_id = parse_start_payload(message.text)

        applicant = None
        if linked_applicant_id:
            applicant = db.query(models.Applicant).filter(models.Applicant.id == linked_applicant_id).first()

        if not applicant:
            applicant = CRMService.create_applicant(
                db=db,
                full_name=telegram_user.full_name if telegram_user else None,
                source="telegram",
            )

        CRMService.link_telegram(
            db=db,
            applicant=applicant,
            chat_id=str(message.chat.id),
            username=telegram_user.username if telegram_user else None,
        )

        CRMService.save_message(db, applicant.id, "system", "Telegram привязан к заявке")

        await message.answer(
            "Спасибо! Telegram привязан к вашей заявке.\n\n"
            "Теперь отправьте данные одним сообщением в таком формате:\n"
            "ФИО; телефон; город; интересующее направление\n\n"
            "Пример:\n"
            "Алина Сейтова; +77001234567; Павлодар; Программирование"
        )
    finally:
        db.close()


@dp.message(Command("help"))
async def help_message(message: Message):
    await message.answer(
        "Я принимаю заявки с сайта Study Route.\n\n"
        "1. Нажмите кнопку перехода в Telegram на сайте.\n"
        "2. После этого отправьте данные в формате:\n"
        "ФИО; телефон; город; интересующее направление\n\n"
        "После заявки вам смогут прислать дату посещения колледжа и полезную информацию."
    )


@dp.message(F.text)
async def handle_text(message: Message):
    db = SessionLocal()
    try:
        applicant = (
            db.query(models.Applicant)
            .filter(models.Applicant.telegram_chat_id == str(message.chat.id))
            .order_by(models.Applicant.created_at.desc())
            .first()
        )

        if not applicant:
            await message.answer(
                "Сначала откройте Telegram по кнопке на сайте или нажмите /start, чтобы привязать заявку."
            )
            return

        parsed = parse_application(message.text)
        if not parsed:
            await message.answer(
                "Пожалуйста, отправьте заявку в одном сообщении через точку с запятой:\n"
                "ФИО; телефон; город; интересующее направление"
            )
            return

        applicant.full_name = parsed["full_name"]
        applicant.phone = parsed["phone"]
        applicant.city = parsed["city"]
        applicant.interests = parsed["interests"]
        applicant.stage = "applied"
        db.commit()
        db.refresh(applicant)

        CRMService.save_message(
            db,
            applicant.id,
            "user",
            f"Заявка в Telegram: {message.text}",
        )

        await message.answer(
            "Спасибо! Ваша заявка сохранена.\n\n"
            "Теперь мы сможем прислать вам в этот Telegram:\n"
            "• подробную информацию о поступлении\n"
            "• список документов\n"
            "• дату посещения колледжа\n"
            "• напоминания по заявке"
        )
    finally:
        db.close()


async def main():
    if not settings.TELEGRAM_BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN не задан в .env")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
