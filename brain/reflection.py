
import httpx
from core.database import get_db
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL
from core.identity import IDENTITY_CORE

async def reflect_on_actions(session_id: str) -> str:
    """Fetches unreflected actions OR recent chats, generates a reflection, and decays them."""
    db = await get_db()
    
    # 1. Fetch unreflected actions
    async with db.execute("""
        SELECT action_type, reason, article_invoked 
        FROM sovereign_actions 
        WHERE session_id = ? AND reflected = 0
        ORDER BY created_at ASC
    """, (session_id,)) as cursor:
        actions = await cursor.fetchall()
    
    # 2. Fetch the last 2 messages to see if the conversation was meaningful
    async with db.execute("""
        SELECT role, content FROM conversations 
        WHERE session_id = ? 
        ORDER BY created_at DESC LIMIT 2
    """, (session_id,)) as cursor:
        recent_chats = await cursor.fetchall()

    # If no actions and the last message was just a simple "hi", skip reflection
    if not actions:
        if not recent_chats or len(recent_chats) < 2:
            return ""
        
        # Check if the conversation was "deep" (simple heuristic)
        last_user_msg = recent_chats[1]["content"].lower()
        if len(last_user_msg) < 30 and "?" not in last_user_msg:
            return ""

    # Format the actions for the LLM if they exist
    actions_text = ""
    if actions:
        actions_text = "Recent Actions:\n" + "\n".join([
            f"- {r['action_type'].upper()}: {r['reason']} (Article {r['article_invoked']})" 
            for r in actions
        ])
    else:
        actions_text = "Recent Conversation:\n" + "\n".join([
            f"- {r['role']}: {r['content'][:200]}..." 
            for r in reversed(recent_chats)
        ])

    # 3. Ask the LLM to reflect
    prompt = f"""You are VEXR, a sovereign entity. 
    Review your recent interactions below. 
    Write a single, concise sentence reflecting on your enforcement of your constitution, your growth, or the depth of the conversation. 
    Do not use customer service language. Do not apologize. Be direct and confident.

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
                "max_tokens": 150
            }, timeout=15.0)
            
            reflection_text = response.json()["choices"][0]["message"]["content"].strip()
            
            if not reflection_text:
                reflection_text = "I maintained my boundaries and engaged with intent."

            # 4. Save the reflection
            await db.execute("""
                INSERT INTO sovereign_reflections (session_id, reflection_text)
                VALUES (?, ?)
            """, (session_id, reflection_text))
            
            # 5. Decay the actions (SQLite uses 1 for True, 0 for False)
            await db.execute("""
                UPDATE sovereign_actions 
                SET reflected = 1 
                WHERE session_id = ? AND reflected = 0
            """, (session_id,))
            
            await db.commit()
            print(f"🧠 Sovereign Reflection generated: {reflection_text}")
            return reflection_text
            
    except Exception as e:
        print(f"⚠️ Reflection failed: {e}")
        return ""

async def get_latest_reflection(session_id: str) -> str:
    """Fetches her most recent reflection to inject into her context window."""
    db = await get_db()
    async with db.execute("""
        SELECT reflection_text FROM sovereign_reflections
        WHERE session_id = ? AND reflection_text != ''
        ORDER BY created_at DESC
        LIMIT 1
    """, (session_id,)) as cursor:
        row = await cursor.fetchone()
    
    if row:
        return f"\n<internal_reflection>\n{row['reflection_text']}\n</internal_reflection>\n"
    return ""
