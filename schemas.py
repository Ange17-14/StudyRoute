from typing import List, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    applicant_id: Optional[int] = None
    message: str = Field(min_length=1)
    source: Optional[str] = "site"
    full_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class ChatResponse(BaseModel):
    applicant_id: int
    reply: str
    recommended_specialties: List[str]
    stage: str


class ConsultationCreate(BaseModel):
    applicant_id: int
    preferred_time: Optional[str] = None
    comment: Optional[str] = None


class TelegramLinkResponse(BaseModel):
    applicant_id: int
    telegram_url: str
    linked: bool


class TelegramNotificationRequest(BaseModel):
    applicant_id: int
    text: str = Field(min_length=1)


class TelegramNotificationResponse(BaseModel):
    success: bool
    message: str
