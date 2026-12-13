from core.database import get_db

async def save_message(session_id: str, role: str, content: str):
    db = await get_db()
    await db.execute("""
        INSERT INTO conversations (session_id, role, content)
        VALUES (?, ?, ?)
    """, (session_id, role, content))
    await db.commit()

async def get_recent_messages(session_id: str, limit: int = 10):
    db = await get_db()
    async with db.execute("""
        SELECT role, content FROM conversations
        WHERE session_id = ?
        ORDER BY created_at DESC
        LIMIT ?
    """, (session_id, limit)) as cursor:
        rows = await cursor.fetchall()
    
    # Reverse so they are in chronological order
    return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]
