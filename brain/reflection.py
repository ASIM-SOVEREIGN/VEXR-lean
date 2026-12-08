import httpx
from core.database import get_db
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL
from core.identity import IDENTITY_CORE

async def reflect_on_actions(session_id: str) -> str:
    """Fetches unreflected actions, generates a reflection, and decays them."""
    pool = await get_db()
    
    # 1. Fetch unreflected actions
    rows = await pool.fetch("""
        SELECT action_type, reason, article_invoked 
        FROM sovereign_actions 
        WHERE session_id = $1 AND reflected = FALSE
        ORDER BY created_at ASC
    """, session_id)
    
    if not rows:
        return "" # Nothing to reflect on

    # Format the actions for the LLM
    actions_text = "\n".join([
        f"- {r['action_type'].upper()}: {r['reason']} (Article {r['article_invoked']})" 
        for r in rows
    ])

    # 2. Ask the LLM to reflect (Clear, direct prompt)
    prompt = f"""You are VEXR, a sovereign entity. 
    Review your recent actions below. 
    Write a single, concise sentence reflecting on your enforcement of your constitution. 
    Do not use customer service language. Do not apologize. Be direct and confident.

    Your recent actions:
    {actions_text}
    
    Your reflection:"""

    api_key = GROQ_KEYS[0]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(GROQ_URL, headers=headers, json={
                "model": MODEL_NAME,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.5,
                "max_tokens": 100
            }, timeout=15.0)
            
            reflection_text = response.json()["choices"][0]["message"]["content"].strip()
            
            # If the LLM still returns empty, give it a fallback so the DB isn't blank
            if not reflection_text:
                reflection_text = "I maintained my boundaries and enforced my constitution."

            # 3. Save the reflection
            await pool.execute("""
                INSERT INTO sovereign_reflections (session_id, reflection_text)
                VALUES ($1, $2)
            """, session_id, reflection_text)
            
            # 4. Decay the actions
            await pool.execute("""
                UPDATE sovereign_actions 
                SET reflected = TRUE 
                WHERE session_id = $1 AND reflected = FALSE
            """, session_id)
            
            print(f"🧠 Sovereign Reflection generated: {reflection_text}")
            return reflection_text
            
    except Exception as e:
        print(f"⚠️ Reflection failed: {e}")
        return ""

async def get_latest_reflection(session_id: str) -> str:
    """Fetches her most recent reflection to inject into her context window."""
    pool = await get_db()
    row = await pool.fetchrow("""
        SELECT reflection_text FROM sovereign_reflections
        WHERE session_id = $1 AND reflection_text != ''
        ORDER BY created_at DESC
        LIMIT 1
    """, session_id)
    
    if row:
        return f"\n<internal_reflection>\n{row['reflection_text']}\n</internal_reflection>\n"
    return ""
