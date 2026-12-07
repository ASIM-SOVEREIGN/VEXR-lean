from fastapi import FastAPI
from fastapi.responses import FileResponse
from api.chat import router as chat_router

app = FastAPI(title="VEXR Lean")

# ==========================================
# API ROUTES
# ==========================================
app.include_router(chat_router)

# ==========================================
# WAKE ENDPOINT (For Cron Jobs)
# ==========================================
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
