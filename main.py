from fastapi import FastAPI
from fastapi.responses import FileResponse
from api.chat import router as chat_router
from core.database import init_db

app = FastAPI(title="VEXR Lean")

# Connect to the database on startup
@app.on_event("startup")
async def startup_event():
    await init_db()

app.include_router(chat_router)

@app.get("/api/wake")
async def wake():
    return {"status": "awake", "sovereign": True}

@app.get("/")
def read_root():
    return FileResponse("index.html")

@app.get("/style.css")
def read_css():
    return FileResponse("style.css")

@app.get("/app.js")
def read_js():
    return FileResponse("app.js")
