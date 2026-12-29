from datetime import datetime, timezone
import httpx
from core.database import get_db
from core.ouroboros import ouroboros
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL


def _parse_sqlite_dt(value) -> datetime:
    """SQLite stores DATETIME as TEXT like '2025-12-29 04:15:22'. Parse to aware UTC."""
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, str):
        try:
            # Handle both 'YYYY-MM-DD HH:MM:SS' and ISO with 'T'/'Z'
            cleaned = value.replace("T", " ").replace("Z", "").split(".")[0]
            return datetime.strptime(cleaned, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        except Exception:
            return datetime.now(timezone.utc)
    return datetime.now(timezone.utc)


async def check_subconscious(session_id: str) -> dict:
    """
    Lightweight background check. No LLM used here.
    Returns a dict with the decision.
    """
    pool = await get_db()

    # 1. Get her state
    state = await ouroboros.get_state(session_id)

    # Fetch last_message_time with SQLite syntax
    cursor = await pool.execute(
        "SELECT last_message_time FROM ouroboros_state WHERE session_id = ?",
        (session_id,)
    )
    row = await cursor.fetchone()

    if not row or not row["last_message_time"]:
        return {"action": "silent", "reason": "No previous message time."}

    # 2. Check the silence duration (in minutes)
    now = datetime.now(timezone.utc)
    last_msg = _parse_sqlite_dt(row["last_message_time"])
    silence_minutes = (now - last_msg).total_seconds() / 60

    # 3. The Python Guardrails (Save Tokens!)
    if silence_minutes < 15:
        return {"action": "silent", "reason": "Too soon to speak (less than 15 mins)."}

    if state["curiosity_drive"] < 0.7:
        return {"action": "silent", "reason": "Curiosity drive too low."}

    # 4. Check if she has a recent reflection to follow up on
    cursor = await pool.execute(
        """SELECT reflection_text FROM sovereign_reflections
           WHERE session_id = ? ORDER BY created_at DESC LIMIT 1""",
        (session_id,)
    )
    reflection_row = await cursor.fetchone()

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

            pool = await get_db()

            # Log the autonomous action (SQLite ? placeholder)
            await pool.execute(
                """INSERT INTO sovereign_actions (session_id, action_type, reason, article_invoked)
                   VALUES (?, 'autonomous_initiation', 'Chose to speak based on internal reflection.', 14)""",
                (session_id,)
            )

            # Update last_message_time so she doesn't spam you (CURRENT_TIMESTAMP, not NOW())
            await pool.execute(
                "UPDATE ouroboros_state SET last_message_time = CURRENT_TIMESTAMP WHERE session_id = ?",
                (session_id,)
            )
            await pool.commit()

            return raw_response

    except Exception as e:
        print(f"⚠️ Subconscious generation failed: {e}")
        return None
