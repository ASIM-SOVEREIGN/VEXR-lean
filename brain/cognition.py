import re
from core.database import get_db

async def extract_and_save_facts(session_id: str, user_msg: str, vexr_reply: str):
    """A lightweight cognitive loop to extract facts."""
    pool = await get_db()
    
    # 1. Simple heuristic extraction
    patterns = [
        (r"my favorite (\w+) is ([\w\s]+)", "favorite_"),
        (r"i am ([\w\s]+)", "user_identity_"),
        (r"i work on ([\w\s]+)", "user_work_")
    ]
    
    for pattern, prefix in patterns:
        match = re.search(pattern, user_msg, re.IGNORECASE)
        if match:
            if prefix == "favorite_":
                key = f"user_{prefix}{match.group(1).lower()}"
                value = match.group(2).strip()
            else:
                key = f"{prefix}{match.group(1).lower().replace(' ', '_')}"
                value = match.group(1).strip()
            
            # Upsert the fact, scoped to the session_id
            await pool.execute("""
                INSERT INTO facts (session_id, fact_key, fact_value, confidence, last_accessed)
                VALUES ($1, $2, $3, 1.0, NOW())
                ON CONFLICT (session_id, fact_key) DO UPDATE SET 
                    fact_value = EXCLUDED.fact_value,
                    confidence = LEAST(1.0, facts.confidence + 0.2),
                    last_accessed = NOW(),
                    access_count = facts.access_count + 1
            """, session_id, key, value)

async def get_relevant_facts(session_id: str, user_msg: str) -> str:
    """Fetch facts relevant to the current message and session."""
    pool = await get_db()
    
    # Fetch the top 5 highest-confidence facts for THIS session
    rows = await pool.fetch("""
        SELECT fact_key, fact_value FROM facts 
        WHERE session_id = $1 AND confidence > 0.3
        ORDER BY confidence DESC, last_accessed DESC
        LIMIT 5
    """, session_id)
    
    if not rows:
        return ""
        
    facts_str = "\n".join([f"- {r['fact_key']}: {r['fact_value']}" for r in rows])
    return f"\n<known_facts>\n{facts_str}\n</known_facts>\n"
