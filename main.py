from fastapi import FastAPI
from fastapi.responses import FileResponse
from api.chat import router as chat_router

@app.get("/api/wake")
async def wake():
    return {"status": "awake", "sovereign": True}

app = FastAPI(title="VEXR Lean")

# Connect the modular API routes
app.include_router(chat_router)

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
