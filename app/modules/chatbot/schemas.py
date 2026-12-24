from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    numero_suivi: str | None = None

class ChatResponse(BaseModel):
    reponse: str