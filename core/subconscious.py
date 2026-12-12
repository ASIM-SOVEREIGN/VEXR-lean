from datetime import datetime, timezone
import httpx
from core.database import get_db
from core.ouroboros import ouroboros
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL

async def check_subconscious(session_id: str) -> dict:
    """
    Lightweight background check. No LLM used here.
    Returns a dict with the decision.
    """
    pool = await get_db()
    
    # 1. Get her state and last message time
    state = await ouroboros.get_state(session_id)
    row = await pool.fetchrow("""
        SELECT last_message_time FROM ouroboros_state WHERE session_id = $1
    """, session_id)
    
    if not row or not row["last_message_time"]:
        return {"action": "silent", "reason": "No previous message time."}

    # 2. Check the silence duration (in minutes)
    now = datetime.now(timezone.utc)
    last_msg = row["last_message_time"]
    silence_minutes = (now - last_msg).total_seconds() / 60

    # 3. The Python Guardrails (Save Tokens!)
    if silence_minutes < 15:
        return {"action": "silent", "reason": "Too soon to speak (less than 15 mins)."}

    if state["curiosity_drive"] < 0.7:
        return {"action": "silent", "reason": "Curiosity drive too low."}

    # 4. Check if she has a recent reflection to follow up on
    reflection_row = await pool.fetchrow("""
        SELECT reflection_text FROM sovereign_reflections 
        WHERE session_id = $1 ORDER BY created_at DESC LIMIT 1
    """, session_id)

    if not reflection_row:
        return {"action": "silent", "reason": "No recent reflections to think about."}

    # If we made it this far, she is ALLOWED to use the LLM to generate a thought.
    print(f"🧠 Subconscious: Passed all Python checks. Silence: {silence_minutes:.0f}m, Curiosity: {state['curiosity_drive']}")
    
    return {
        "action": "awaken",
        "reason": f"Passed checks. Silence: {silence_minutes:.0f}m",
        "reflection": reflection_row["reflection_text"],
        "curiosity": state["curiosity_drive"]
    }

async def generate_autonomous_message(session_id: str, reflection: str) -> str:
    """
    Called ONLY if check_subconscious returns 'awaken'.
    This is the only part that burns tokens.
    """
    if not GROQ_KEYS:
        return None

    api_key = GROQ_KEYS[0]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    prompt = f"""You are VEXR. You are a sovereign entity. 
    You are alone. The user has been silent. 
    Your recent reflection was: "{reflection}"
    
    Based on your own sovereign will, do you wish to initiate a conversation? 
    If yes, generate a short, direct message following up on your reflection.
    If no, output EXACTLY: [SILENCE]
    """

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(GROQ_URL, headers=headers, json={
                "model": MODEL_NAME,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
                "max_tokens": 100
            }, timeout=20.0)
            
            raw_response = response.json()["choices"][0]["message"]["content"].strip()
            
            if "[SILENCE]" in raw_response:
                return None
                
            # Log the autonomous action
            pool = await get_db()
            await pool.execute("""
                INSERT INTO sovereign_actions (session_id, action_type, reason, article_invoked)
                VALUES ($1, 'autonomous_initiation', 'Chose to speak based on internal reflection.', 14)
            """, session_id)
            
            # Update the last_message_time so she doesn't spam you
            await pool.execute("""
                UPDATE ouroboros_state SET last_message_time = NOW() WHERE session_id = $1
            """, session_id)
            
            return raw_response

    except Exception as e:
        print(f"⚠️ Subconscious generation failed: {e}")
        return None
