"""
DOCTA IA — Endpoint Diagnostic
Propriete intellectuelle © BIBI ONDOUA
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.core.config import settings
from app.services.ai.medical_ai import process_medical_chat, detect_emergency

router = APIRouter()


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]
    mode: str = "patient"       # patient | pro
    lang: str = "auto"          # auto = détection automatique
    user_age: Optional[int] = None
    user_gender: Optional[str] = None
    is_pediatric: Optional[bool] = False


class ChatResponse(BaseModel):
    response: str
    is_emergency: bool = False
    urgency_level: int = 0
    lang: str = "fr"
    remedies: list = []
    source: str = "claude_api"  # claude_api | offline_database | emergency_system


@router.post("/chat", response_model=ChatResponse)
async def chat_diagnosis(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Endpoint principal de diagnostic conversationnel.
    - Online: Claude API avec prompt médical expert
    - Offline: Base médicale embarquée
    - Multilingue: détection automatique
    - Pharmacopée mondiale incluse
    """
    messages = [{"role": m.role, "content": m.content} for m in request.messages]

    # Enrichir le contexte si pédiatrique
    if request.is_pediatric and messages:
        messages[0]["content"] = f"[PEDIATRIE] {messages[0]['content']}"

    result = await process_medical_chat(
        messages=messages,
        api_key=settings.OPENAI_API_KEY,  # Clé API Claude
        mode=request.mode,
        lang=request.lang
    )

    return ChatResponse(**result)


@router.post("/emergency-check")
async def check_emergency(text: str, lang: str = "auto"):
    """Vérification d'urgence vitale."""
    from app.services.ai.medical_ai import detect_lang
    if lang == "auto":
        lang = detect_lang(text)
    return detect_emergency(text, lang)


@router.get("/remedies/{symptom}")
async def get_world_remedies(symptom: str, lang: str = "fr"):
    """Pharmacopée mondiale pour un symptôme donné."""
    from app.services.ai.medical_ai import WORLD_PHARMACOPOEIA, get_offline_remedies
    remedies = get_offline_remedies(symptom, lang)
    return {
        "symptom": symptom,
        "lang": lang,
        "remedies": remedies,
        "disclaimer": "Ces remèdes sont complémentaires. Consultez toujours un professionnel de santé."
    }
