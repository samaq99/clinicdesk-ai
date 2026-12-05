import openai
import structlog
from fastapi import APIRouter, Depends, HTTPException

from app.agent.graph import build_agent
from app.agent.llm import get_llm
from app.agent.tools import make_tools
from app.dependencies import current_patient, get_slots_repo
from app.schemas import ChatIn
from app.services.safety import emergency_reply

SYSTEM_PROMPT = (
    "You are a booking assistant for a family clinic. "
    "Only help with listing and booking appointment slots. "
    "Never give a diagnosis or medical advice. "
    "Use the tools. Never invent a slot."
)

logger = structlog.get_logger()
router = APIRouter()


@router.post("/chat")
def chat_endpoint(
    body: ChatIn,
    patient_id: int = Depends(current_patient),
    repo=Depends(get_slots_repo),
    llm=Depends(get_llm),
) -> dict:
    urgent = emergency_reply(body.message)
    if urgent:
        return {"reply": urgent}

    agent = build_agent(llm, make_tools(repo, patient_id))
    messages = [("system", SYSTEM_PROMPT), ("user", body.message)]
    try:
        result = agent.invoke({"messages": messages}, config={"recursion_limit": 10})
    except openai.APIError as e:
        logger.warning("model_failed", error=type(e).__name__)
        raise HTTPException(status_code=503, detail="The assistant is busy. Try again.") from e
    return {"reply": result["messages"][-1].content}
