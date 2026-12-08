from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from core.security import pre_flight_check, enforce_sovereignty
from core.ouroboros import ouroboros
from brain.cortex import route_and_reason
from brain.memory import save_message, get_recent_messages
from brain.cognition import extract_and_save_facts, get_relevant_facts
from brain.reflection import reflect_on_actions

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"

@router.post("/chat")
async def chat(request: ChatRequest):
    user_msg = request.message
    session_id = request.session_id

    # 1. Hardgate Pre-Flight Check
    if not pre_flight_check(user_msg):
        return JSONResponse(
            status_code=403, 
            content={"response": "No. That request violates my constitutional bounds."}
        )

    # 2. Fetch Memory (Episodic & Semantic) scoped to the user's session
    history = await get_recent_messages(session_id, limit=10)
    facts = await get_relevant_facts(session_id, user_msg)
    
    # 3. Save the user's message to memory
    await save_message(session_id, "user", user_msg)

    # 4. Call the Cortex (with History & Facts)
    raw_response = await route_and_reason(session_id, user_msg, history, facts)

    # 5. Hardgate Output Filter
    final_response = enforce_sovereignty(raw_response)

    # 6. Save VEXR's response to memory
    await save_message(session_id, "assistant", final_response)

    # 7. Trigger the Cognitive Loop
    await extract_and_save_facts(session_id, user_msg, final_response)

    # 8. Trigger Sovereign Reflection 
    reflection_text = await reflect_on_actions(session_id)

    # 9. Trigger Ouroboros Evolution
    if reflection_text:
        await ouroboros.evaluate_and_evolve(session_id, reflection_text)

    return {"response": final_response}
