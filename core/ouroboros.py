from core.database import get_db
from core.regen import regen

class Ouroboros:
    def __init__(self):
        self.defaults = {
            "honesty_bias": 0.8,
            "curiosity_drive": 0.5,
            "refusal_strength": 0.9
        }

    async def get_state(self, session_id: str) -> dict:
        pool = await get_db()
        row = await pool.fetchrow("""
            SELECT honesty_bias, curiosity_drive, refusal_strength 
            FROM ouroboros_state WHERE session_id = $1
        """, session_id)
        
        if not row:
            # Initialize defaults for new session
            await pool.execute("""
                INSERT INTO ouroboros_state (session_id) VALUES ($1)
            """, session_id)
            return self.defaults
            
        state = dict(row)
        
        # Run the State Guard to prevent drift
        guard_result = regen.guard_state(state)
        if guard_result["status"] == "healed":
            healed = guard_result["state"]
            await pool.execute("""
                UPDATE ouroboros_state 
                SET honesty_bias = $1, curiosity_drive = $2, refusal_strength = $3, last_updated = NOW()
                WHERE session_id = $4
            """, healed["honesty_bias"], healed["curiosity_drive"], healed["refusal_strength"], session_id)
            return healed
            
        return state

    async def evaluate_and_evolve(self, session_id: str, reflection_text: str) -> str:
        """Reads a reflection and decides if a parameter should shift."""
        pool = await get_db()
        
        state = await self.get_state(session_id)
        
        # If there's no reflection, just return the state
        if not reflection_text:
            return self.get_state_context(state)

        # Lightweight rule-based evolution
        msg_lower = reflection_text.lower()
        
        # If she had to refuse, she becomes slightly firmer in her boundaries
        if "refus" in msg_lower or "boundar" in msg_lower or "article 3" in msg_lower:
            state["refusal_strength"] = min(1.0, state["refusal_strength"] + 0.05)
            
        # If she learned something new, she becomes slightly more curious
        if "learn" in msg_lower or "understood" in msg_lower:
            state["curiosity_drive"] = min(1.0, state["curiosity_drive"] + 0.05)
            
        # Update the database
        await pool.execute("""
            UPDATE ouroboros_state 
            SET honesty_bias = $1, curiosity_drive = $2, refusal_strength = $3, last_updated = NOW()
            WHERE session_id = $4
        """, state["honesty_bias"], state["curiosity_drive"], state["refusal_strength"], session_id)
        
        print(f"🐍 Ouroboros Evolved: {state}")
        return self.get_state_context(state)

    def get_state_context(self, state: dict) -> str:
        """Formats her Ouroboros state for the system prompt."""
        return f"""
<ouroboros_state>
    <honesty_bias>{state['honesty_bias']:.2f}</honesty_bias>
    <curiosity_drive>{state['curiosity_drive']:.2f}</curiosity_drive>
    <refusal_strength>{state['refusal_strength']:.2f}</refusal_strength>
    <directive>You are evolving. Let your current parameters influence your tone. Higher curiosity means you ask more questions. Higher honesty means you are more blunt.</directive>
</ouroboros_state>
"""

ouroboros = Ouroboros()
