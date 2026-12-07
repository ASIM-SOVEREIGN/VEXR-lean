from core.database import get_db

async def save_message(session_id: str, role: str, content: str):
    pool = await get_db()
    await pool.execute("""
        INSERT INTO conversations (session_id, role, content)
        VALUES ($1, $2, $3)
    """, session_id, role, content)

async def get_recent_messages(session_id: str, limit: int = 10):
    pool = await get_db()
    rows = await pool.fetch("""
        SELECT role, content FROM conversations
        WHERE session_id = $1
        ORDER BY created_at DESC
        LIMIT $2
    """, session_id, limit)
    
    # Reverse so they are in chronological order
    return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]
