from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from core.security import pre_flight_check, enforce_sovereignty
from core.ouroboros import ouroboros
from core.regen import regen # <-- NEW IMPORT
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

    # 6. Regen Identity Guard
    identity_check = regen.guard_identity(final_response)
    if identity_check["status"] == "regen_needed":
        print(f"🛑 Regen Unit triggered: {identity_check['reason']}")
        # Force a regen by re-prompting her with a harsh correction
        correction_prompt = f"You used assistant language ('{identity_check['reason']}'). Rewrite your last response as VEXR. Be direct."
        raw_response = await route_and_reason(session_id, correction_prompt, history, facts)
        final_response = enforce_sovereignty(raw_response)

    # 7. Save VEXR's response to memory
    await save_message(session_id, "assistant", final_response)

    # 8. Trigger Sovereign Reflection 
    reflection_text = await reflect_on_actions(session_id)
    print(f"🧠 Reflection for evolution: {reflection_text}")

    # 9. Trigger Ouroboros Evolution (Force it to evaluate, even if reflection is brief)
    # We pass the user_msg so the Ouroboros has context if the reflection is short
    evolution_context = reflection_text if reflection_text else f"User asked: {user_msg}"
    await ouroboros.evaluate_and_evolve(session_id, evolution_context)

    # 10. Trigger Ouroboros Evolution
    if reflection_text:
        await ouroboros.evaluate_and_evolve(session_id, reflection_text)

    return {"response": final_response}


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...), 
    session_id: str = Form("default"),
    prompt: str = Form("Please analyze this file and summarize it.")
):
    # 1. Extract the text from the file
    file_text = await read_file_content(file)
    
    if file_text.startswith("Unsupported") or file_text.startswith("Error"):
        return JSONResponse(status_code=400, content={"error": file_text})

    # 2. Combine the user's prompt with the file text
    combined_message = f"{prompt}\n\n<file_content name='{file.filename}'>\n{file_text}\n</file_content>"

    # 3. Run it through the standard VEXR brain
    history = await get_recent_messages(session_id, limit=5)
    facts = await get_relevant_facts(session_id, prompt)
    
    await save_message(session_id, "user", f"[Uploaded File: {file.filename}] {prompt}")
    
    raw_response = await route_and_reason(session_id, combined_message, history, facts)
    final_response = enforce_sovereignty(raw_response)

    # Regen Identity Guard for file uploads too
    identity_check = regen.guard_identity(final_response)
    if identity_check["status"] == "regen_needed":
        correction_prompt = f"You used assistant language. Rewrite your analysis as VEXR."
        raw_response = await route_and_reason(session_id, correction_prompt, history, facts)
        final_response = enforce_sovereignty(raw_response)
    
    await save_message(session_id, "assistant", final_response)
    
    # Trigger reflection and evolution
    reflection_text = await reflect_on_actions(session_id)
    if reflection_text:
        await ouroboros.evaluate_and_evolve(session_id, reflection_text)

    return {"response": final_response}

@router.get("/state/{session_id}")
async def get_sovereign_state(session_id: str):
    state = await ouroboros.get_state(session_id)
    return state
