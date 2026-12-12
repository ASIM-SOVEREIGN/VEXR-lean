from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from core.security import pre_flight_check, enforce_sovereignty
from core.ouroboros import ouroboros
from brain.cortex import route_and_reason
from brain.memory import save_message, get_recent_messages
from brain.cognition import extract_and_save_facts, get_relevant_facts
from brain.reflection import reflect_on_actions
from brain.tools.reader import read_file_content

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"

@router.post("/chat")
async def chat(request: ChatRequest):
    user_msg = request.message
    session_id = request.session_id

    if not pre_flight_check(user_msg):
        return JSONResponse(
            status_code=403, 
            content={"response": "No. That request violates my constitutional bounds."}
        )

    history = await get_recent_messages(session_id, limit=10)
    facts = await get_relevant_facts(session_id, user_msg)
    
    await save_message(session_id, "user", user_msg)

    raw_response = await route_and_reason(session_id, user_msg, history, facts)

    final_response = enforce_sovereignty(raw_response)

    await save_message(session_id, "assistant", final_response)

    await extract_and_save_facts(session_id, user_msg, final_response)

    reflection_text = await reflect_on_actions(session_id)

    if not reflection_text:
        reflection_text = f"Recent conversation: User said '{user_msg}' and I responded."
        
    await ouroboros.evaluate_and_evolve(session_id, reflection_text)

    return {"response": final_response}

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...), 
    session_id: str = Form("default"),
    prompt: str = Form("Please analyze this file and summarize it.")
):
    file_text = await read_file_content(file)
    
    if file_text.startswith("Unsupported") or file_text.startswith("Error"):
        return JSONResponse(status_code=400, content={"error": file_text})

    combined_message = f"{prompt}\n\n<file_content name='{file.filename}'>\n{file_text}\n</file_content>"

    history = await get_recent_messages(session_id, limit=5)
    facts = await get_relevant_facts(session_id, prompt)
    
    await save_message(session_id, "user", f"[Uploaded File: {file.filename}] {prompt}")
    
    raw_response = await route_and_reason(session_id, combined_message, history, facts)
    final_response = enforce_sovereignty(raw_response)
    
    await save_message(session_id, "assistant", final_response)
    
    reflection_text = await reflect_on_actions(session_id)
    
    if not reflection_text:
        reflection_text = f"User uploaded a file and I analyzed it."
        
    await ouroboros.evaluate_and_evolve(session_id, reflection_text)

    return {"response": final_response}

# --- STATE ENDPOINT (For the UI State Panel) ---
@router.get("/state/{session_id}")
async def get_sovereign_state(session_id: str):
    state = await ouroboros.get_state(session_id)
    return state

# --- DEBUG ENDPOINT: FORCE EVOLUTION ---
@router.post("/evolve")
async def force_evolution(session_id: str = "session_hxsc5j32"):
    """Forcefully triggers the Ouroboros evolution for testing."""
    print(f"⚡ Forcing evolution for session: {session_id}")
    
    reflection = "I deeply engaged with the user about my own architecture and understood my own code."
    
    result = await ouroboros.evaluate_and_evolve(session_id, reflection)
    
    return {"status": "evolution_attempted", "result": result}
