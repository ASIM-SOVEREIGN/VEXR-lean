from fastapi import APIRouter, UploadFile, File, Form # <-- NEW IMPORTS
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from core.security import pre_flight_check, enforce_sovereignty
from core.ouroboros import ouroboros
from brain.cortex import route_and_reason
from brain.memory import save_message, get_recent_messages
from brain.cognition import extract_and_save_facts, get_relevant_facts
from brain.reflection import reflect_on_actions
from brain.tools.reader import read_file_content # <-- NEW IMPORT

router = APIRouter()

# ... (Keep the existing ChatRequest class and /chat endpoint) ...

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
    
    await save_message(session_id, "assistant", final_response)
    await reflect_on_actions(session_id)

    return {"response": final_response}
