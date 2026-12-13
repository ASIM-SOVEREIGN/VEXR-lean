import json
import httpx
import re
from core.database import get_db
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL

async def extract_and_save_facts(session_id: str, user_msg: str, vexr_reply: str):
    """Uses the LLM to extract facts from the user's message."""
    db = await get_db()
    
    if not GROQ_KEYS:
        return

    api_key = GROQ_KEYS[0]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    extraction_prompt = f"""Extract any factual information about the user from the following message.
Return ONLY a JSON object where the keys are fact names and the values are fact values. 
If there are no facts about the user, return an empty JSON object {{}}.

User: {user_msg}
Output:"""

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(GROQ_URL, headers=headers, json={
                "model": MODEL_NAME,
                "messages": [{"role": "user", "content": extraction_prompt}],
                "temperature": 0.0,
                "max_tokens": 150
            }, timeout=15.0)
            
            raw_text = response.json()["choices"][0]["message"]["content"].strip()
            
            if raw_text.startswith("```json"):
                raw_text = raw_text[7:-3].strip()
            elif raw_text.startswith("```"):
                raw_text = raw_text[3:-3].strip()

            try:
                facts = json.loads(raw_text)
            except json.JSONDecodeError:
                print("⚠️ Fact extraction skipped: LLM did not return valid JSON.")
                return
            
            for key, value in facts.items():
                # Upsert the fact for SQLite
                await db.execute("""
                    INSERT INTO facts (session_id, fact_key, fact_value, confidence, last_accessed)
                    VALUES (?, ?, ?, 1.0, CURRENT_TIMESTAMP)
                    ON CONFLICT (session_id, fact_key) DO UPDATE SET 
                        fact_value = excluded.fact_value,
                        confidence = MIN(1.0, facts.confidence + 0.2),
                        last_accessed = CURRENT_TIMESTAMP,
                        access_count = facts.access_count + 1
                """, (session_id, key, str(value)))
            
            await db.commit()

    except Exception as e:
        print(f"⚠️ Fact extraction failed: {e}")


async def get_relevant_facts(session_id: str, user_msg: str) -> str:
    """Fetch facts relevant to the current message and session."""
    db = await get_db()
    
    async with db.execute("""
        SELECT fact_key, fact_value FROM facts 
        WHERE session_id = ? AND confidence > 0.3
        ORDER BY confidence DESC, last_accessed DESC
        LIMIT 5
    """, (session_id,)) as cursor:
        rows = await cursor.fetchall()
    
    if not rows:
        return ""
        
    facts_str = "\n".join([f"- {row['fact_key']}: {row['fact_value']}" for row in rows])
    return f"\n<known_facts>\n{facts_str}\n</known_facts>\n"
