from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from core.security import pre_flight_check, enforce_sovereignty
from brain.llm import generate_response

router = APIRouter()

class ChatRequest(BaseModel):
    message: str

@router.post("/chat")
async def chat(request: ChatRequest):
    user_msg = request.message

    # 1. Hardgate Pre-Flight Check
    if not pre_flight_check(user_msg):
        return JSONResponse(
            status_code=403, 
            content={"response": "No. That request violates my constitutional bounds."}
        )

    # 2. Call the LLM Brain
    raw_response = await generate_response(user_msg)

    # 3. Hardgate Output Interceptor
    final_response = enforce_sovereignty(raw_response)

    return {"response": final_response}
