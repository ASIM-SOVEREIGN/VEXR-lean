from datetime import datetime, timezone
from core.database import get_db
from core.ouroboros import ouroboros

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
