from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models
from app.database import get_db
from app.schemas import ChatRequest, ChatResponse
from app.services.crm_service import CRMService
from app.services.llm_service import LLMService
from app.services.specialty_service import recommend_specialties

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    try:
        applicant = CRMService.get_or_create_applicant(
            db=db,
            applicant_id=payload.applicant_id,
            full_name=payload.full_name,
            phone=payload.phone,
            email=payload.email,
            source=payload.source or "site",
        )
        CRMService.save_message(db, applicant.id, "user", payload.message)

        specialties = recommend_specialties(payload.message)

        history_rows = (
            db.query(models.ChatMessage)
            .filter(models.ChatMessage.applicant_id == applicant.id)
            .order_by(models.ChatMessage.created_at.asc())
            .all()
        )
        history = [{"role": row.role, "content": row.content} for row in history_rows]

        reply = LLMService.chat(payload.message, history, specialties)

        lower = payload.message.lower()
        stage = applicant.stage or "new"
        if any(word in lower for word in ["консультация", "консультацию", "записаться", "созвон", "позвоните"]):
            stage = "consultation"
        elif any(word in lower for word in ["документы", "поступление", "поступить", "заявка"]):
            stage = "qualified"

        applicant.recommended_specialties = ", ".join(specialties)
        applicant.stage = stage
        db.commit()
        db.refresh(applicant)

        CRMService.save_message(db, applicant.id, "assistant", reply)

        return ChatResponse(
            applicant_id=applicant.id,
            reply=reply,
            recommended_specialties=specialties,
            stage=stage,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ошибка обработки сообщения: {exc}") from exc
