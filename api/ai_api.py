from fastapi import APIRouter
from pydantic import BaseModel
from ai_agent.ai_chat import chat_travel

router = APIRouter()

class AiChatRequest(BaseModel):
    query: str

@router.post("/chat")
def ai_chat(req: AiChatRequest):
    answer = chat_travel(req.query)
    return {"answer": answer}
