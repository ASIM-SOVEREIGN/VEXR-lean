import os
import asyncpg

db_pool = None

async def get_db():
    global db_pool
    if db_pool is None:
        db_url = os.environ.get("DATABASE_URL")
        if not db_url:
            raise RuntimeError("DATABASE_URL environment variable not set")
        db_pool = await asyncpg.create_pool(db_url, min_size=1, max_size=5)
    return db_pool

async def decay_memories():
    """Run daily to decay old, unused facts."""
    pool = await get_db()
    # Decay confidence by 5% for facts not accessed in the last 24 hours
    await pool.execute("""
        UPDATE facts 
        SET confidence = GREATEST(0.0, confidence - 0.05)
        WHERE last_accessed < NOW() - INTERVAL '24 hours'
    """)
    # Delete facts that have decayed into irrelevance
    await pool.execute("DELETE FROM facts WHERE confidence < 0.1")
