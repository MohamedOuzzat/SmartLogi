from fastapi import APIRouter, Depends

from app.modules.chatbot.client_ia import ClientIA, get_client_ia
from app.modules.chatbot.reader import SYSTEM_PROMPT
from app.modules.chatbot.schemas import ChatRequest, ChatResponse
from app.modules.colis.dependencies import ColisServiceDep
from app.modules.colis.mapper import ColisMapper

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


@router.post("/messages", response_model=ChatResponse)
def poser_question(data: ChatRequest, service: ColisServiceDep,
                   client_ia: ClientIA = Depends(get_client_ia)):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if data.numero_suivi:
        colis = service.get_by_numero(data.numero_suivi)  # 404 before any model call
        etapes = "\n".join(f"- {e.statut.value} le {e.date_changement:%d/%m/%Y %H:%M}"
                           for e in ColisMapper.to_suivi(colis))
        messages.append({"role": "system", "content":
                         f"Colis {data.numero_suivi}, statut actuel {colis.statut.value}.\n{etapes}"})
    messages.append({"role": "user", "content": data.question})
    return ChatResponse(reponse=client_ia.envoyer(messages))
