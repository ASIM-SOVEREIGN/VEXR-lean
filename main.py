from fastapi import FastAPI
from fastapi.responses import FileResponse
from api.chat import router as chat_router
from core.database import init_db
from core.config import GROQ_KEYS, MODEL_NAME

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
