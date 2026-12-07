from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from core.security import pre_flight_check, enforce_sovereignty
from brain.cortex import route_and_reason
from brain.memory import save_message, get_recent_messages
from brain.cognition import extract_and_save_facts, get_relevant_facts

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"

@router.post("/chat")
async def chat(request: ChatRequest):
    user_msg = request.message
    session_id = request.session_id

    # 1. Hardgate
    if not pre_flight_check(user_msg):
        return JSONResponse(
            status_code=403, 
            content={"response": "No. That request violates my constitutional bounds."}
        )

    # 2. Memory Fetch
    history = await get_recent_messages(session_id, limit=10)
    facts = await get_relevant_facts(user_msg)
    await save_message(session_id, "user", user_msg)

    # 3. Cortex / Brain
    raw_response = await route_and_reason(user_msg, history, facts)

    # 4. Hardgate Output
    final_response = enforce_sovereignty(raw_response)
    await save_message(session_id, "assistant", final_response)

    # 5. Cognitive Loop
    await extract_and_save_facts(user_msg, final_response)

    return {"response": final_response}
