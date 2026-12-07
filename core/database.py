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

async def init_db():
    pool = await get_db()
    
    # Table 1: Conversations
    await pool.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id SERIAL PRIMARY KEY,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMPTZ DEFAULT NOW()
        )
    """)
    
    # Table 2: Facts (With cognitive loop columns)
    await pool.execute("""
        CREATE TABLE IF NOT EXISTS facts (
            id SERIAL PRIMARY KEY,
            fact_key TEXT UNIQUE NOT NULL,
            fact_value TEXT NOT NULL,
            confidence FLOAT DEFAULT 1.0,
            last_accessed TIMESTAMPTZ DEFAULT NOW(),
            access_count INTEGER DEFAULT 1,
            created_at TIMESTAMPTZ DEFAULT NOW()
        )
    """)
    
    # Table 3: Cognitive Reflections
    await pool.execute("""
        CREATE TABLE IF NOT EXISTS cognitive_reflections (
            id SERIAL PRIMARY KEY,
            reflection TEXT NOT NULL,
            created_at TIMESTAMPTZ DEFAULT NOW()
        )
    """)
    print("✅ Database tables initialized.")

async def decay_memories():
    """Run daily to decay old, unused facts."""
    pool = await get_db()
    await pool.execute("""
        UPDATE facts 
        SET confidence = GREATEST(0.0, confidence - 0.05)
        WHERE last_accessed < NOW() - INTERVAL '24 hours'
    """)
    await pool.execute("DELETE FROM facts WHERE confidence < 0.1")
