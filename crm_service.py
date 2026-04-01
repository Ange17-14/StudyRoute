from sqlalchemy.orm import Session
from app import models


class CRMService:
    @staticmethod
    def create_applicant(db: Session, full_name=None, phone=None, email=None, source="site"):
        applicant = models.Applicant(
            full_name=full_name,
            phone=phone,
            email=email,
            source=source,
            stage="new",
        )
        db.add(applicant)
        db.commit()
        db.refresh(applicant)
        return applicant

    @staticmethod
    def get_or_create_applicant(db: Session, applicant_id=None, full_name=None, phone=None, email=None, source="site"):
        if applicant_id:
            applicant = db.query(models.Applicant).filter(models.Applicant.id == applicant_id).first()
            if applicant:
                return applicant
        return CRMService.create_applicant(db, full_name, phone, email, source)

    @staticmethod
    def save_message(db: Session, applicant_id: int, role: str, content: str):
        msg = models.ChatMessage(applicant_id=applicant_id, role=role, content=content)
        db.add(msg)
        db.commit()
        db.refresh(msg)
        return msg

    @staticmethod
    def link_telegram(db: Session, applicant: models.Applicant, chat_id: str, username: str | None):
        applicant.telegram_chat_id = str(chat_id)
        applicant.telegram_username = username
        if not applicant.source:
            applicant.source = "site+telegram"
        elif "telegram" not in applicant.source:
            applicant.source = f"{applicant.source}+telegram"
        db.commit()
        db.refresh(applicant)
        return applicant
