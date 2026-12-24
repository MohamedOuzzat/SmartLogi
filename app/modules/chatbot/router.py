from fastapi import APIRouter
from app.modules.chatbot.schemas import ChatRequest, ChatResponse
from app.modules.chatbot.client_ia import demander
from app.modules.colis.dependencies import ColisServiceDep
from app.modules.colis.mapper import ColisMapper
from app.modules.chatbot.reader import SYSTEM_PROMPT

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])



@router.post("/messages", response_model=ChatResponse)
def poser_question(data: ChatRequest, service: ColisServiceDep):
    systeme = SYSTEM_PROMPT
    if data.numero_suivi:
        colis = service.get_by_numero(data.numero_suivi)  # lève ColisNotFound si inconnu
        etapes = [(e.statut.value, e.date_changement.isoformat())
                  for e in ColisMapper.to_suivi(colis)]
        systeme += f"\nÉtat du colis {data.numero_suivi} : {etapes}"
    return ChatResponse(reponse=demander(systeme, data.question))