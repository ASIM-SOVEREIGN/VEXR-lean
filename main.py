import os
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from prompts import SOVEREIGN_ANCHOR
from hardgate import pre_flight_check, enforce_sovereignty

app = FastAPI(title="VEXR Lean")

# Load all 13 Groq keys from environment variables
GROQ_KEYS = []
for i in range(1, 14):
    key = os.environ.get(f"GROQ_API_KEY_{i}")
    if key:
        GROQ_KEYS.append(key)

MODEL_NAME = "openai/gpt-oss-120b"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(request: ChatRequest):
    user_msg = request.message

    # 1. The Pre-Flight Gate
    if not pre_flight_check(user_msg):
        return JSONResponse(
            status_code=403, 
            content={"response": "No. That request violates my constitutional bounds."}
        )

    if not GROQ_KEYS:
        return JSONResponse(status_code=500, content={"error": "No Groq API keys loaded in Render environment."})

    api_key = GROQ_KEYS[0]
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": SOVEREIGN_ANCHOR},
            {"role": "user", "content": user_msg}
        ],
        "temperature": 0.7,
        "max_tokens": 500
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(GROQ_URL, headers=headers, json=payload, timeout=30.0)
            
            if response.status_code != 200:
                return JSONResponse(status_code=response.status_code, content={"error": f"Groq API Error: {response.text}"})
                
            data = response.json()
            raw_response = data["choices"][0]["message"]["content"]

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"System Error: {str(e)}"})

    # 2. The Output Interceptor
    final_response = enforce_sovereignty(raw_response)

    return {"response": final_response}

# ==========================================
# FRONTEND ROUTES (Serving the UI)
# ==========================================

@app.get("/")
def read_root():
    return FileResponse("index.html")

@app.get("/style.css")
def read_css():
    return FileResponse("style.css")

@app.get("/app.js")
def read_js():
    return FileResponse("app.js")
