from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models
from app.config import settings
from app.database import get_db
from app.schemas import (
    TelegramLinkResponse,
    TelegramNotificationRequest,
    TelegramNotificationResponse,
)
from app.services.telegram_service import send_message_sync

router = APIRouter(prefix="/api/telegram", tags=["telegram"])


@router.get("/link/{applicant_id}", response_model=TelegramLinkResponse)
def get_telegram_link(applicant_id: int, db: Session = Depends(get_db)):
    applicant = db.query(models.Applicant).filter(models.Applicant.id == applicant_id).first()
    if not applicant:
        raise HTTPException(status_code=404, detail="Абитуриент не найден")

    bot_username = settings.TELEGRAM_BOT_USERNAME.lstrip("@")
    deep_link = f"https://t.me/{bot_username}?start=site_{applicant.id}"

    return TelegramLinkResponse(
        applicant_id=applicant.id,
        telegram_url=deep_link,
        linked=bool(applicant.telegram_chat_id),
    )


@router.post("/notify", response_model=TelegramNotificationResponse)
def notify_applicant(payload: TelegramNotificationRequest, db: Session = Depends(get_db)):
    applicant = db.query(models.Applicant).filter(models.Applicant.id == payload.applicant_id).first()
    if not applicant:
        raise HTTPException(status_code=404, detail="Абитуриент не найден")
    if not applicant.telegram_chat_id:
        raise HTTPException(status_code=400, detail="Telegram ещё не привязан к заявке")
    if not settings.TELEGRAM_BOT_TOKEN:
        raise HTTPException(status_code=400, detail="TELEGRAM_BOT_TOKEN не настроен")

    try:
        send_message_sync(applicant.telegram_chat_id, payload.text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Не удалось отправить сообщение: {exc}") from exc

    return TelegramNotificationResponse(success=True, message="Сообщение отправлено в Telegram")
