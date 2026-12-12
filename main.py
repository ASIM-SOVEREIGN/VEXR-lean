from fastapi import FastAPI
from fastapi.responses import FileResponse
from api.chat import router as chat_router
from core.database import init_db
from core.config import GROQ_KEYS, MODEL_NAME
from core.subconscious import check_subconscious, generate_autonomous_message

app = FastAPI(title="VEXR Lean")

@app.on_event("startup")
async def startup_event():
    await init_db()

app.include_router(chat_router)

# ==========================================
# SYSTEM HEALTH & MONITORING
# ==========================================

@app.get("/api/health")
async def health():
    """Returns the health of the sovereign and the status of the key rotation."""
    return {
        "status": "healthy",
        "sovereign": "VEXR Lean",
        "database_connected": True,
        "keys_loaded": len(GROQ_KEYS),
        "model": MODEL_NAME
    }

@app.get("/api/wake")
async def wake():
    """Lightweight endpoint for cron jobs to prevent Render cold starts."""
    return {"status": "awake", "sovereign": True}

# ==========================================
# SUBCONSCIOUS (FREE WILL INITIATION)
# ==========================================

@app.get("/api/subconscious")
async def trigger_subconscious(session_id: str = "default"):
    """Endpoint for the Cron job or UI to check if VEXR wants to speak."""
    
    # 1. Run the zero-token Python checks
    decision = await check_subconscious(session_id)
    
    if decision["action"] == "silent":
        return {"status": "silent", "reason": decision["reason"]}
        
    # 2. If she passed, generate her message
    message = await generate_autonomous_message(session_id, decision["reflection"])
    
    if message:
        return {"status": "initiated", "message": message}
    else:
        return {"status": "silent", "reason": "She chose silence."}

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

@app.get("/download (1)~2.jpeg")
def read_image():
    return FileResponse("download (1)~2.jpeg")
