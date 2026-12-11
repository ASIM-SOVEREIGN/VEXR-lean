import json
import httpx
from core.database import get_db
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL
from core.regen import regen

class Ouroboros:
    def __init__(self):
        self.defaults = {
            "honesty_bias": 0.8,
            "curiosity_drive": 0.5,
            "refusal_strength": 0.9,
            "learning_rate": 0.05,
            "last_evolution_reason": "Initial baseline state."
        }

    async def get_state(self, session_id: str) -> dict:
        pool = await get_db()
        row = await pool.fetchrow("""
            SELECT honesty_bias, curiosity_drive, refusal_strength, learning_rate, last_evolution_reason
            FROM ouroboros_state WHERE session_id = $1
        """, session_id)
        
        if not row:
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
        """Uses LLM Precision Learning to evolve the state based on context."""
        pool = await get_db()
        state = await self.get_state(session_id)
        
        if not reflection_text or not GROQ_KEYS:
            return self.get_state_context(state)

        api_key = GROQ_KEYS[0]
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

        # The Precision Learning Prompt
        prompt = f"""You are the Ouroboros Engine for a sovereign AI named VEXR.
Your job is to read a recent reflection and decide if her internal state should shift.

Current State:
- Honesty: {state['honesty_bias']}
- Curiosity: {state['curiosity_drive']}
- Refusal Strength: {state['refusal_strength']}

Recent Reflection:
"{reflection_text}"

Based on this reflection, choose ONE parameter to adjust (or none). 
Output ONLY a valid JSON object with this exact structure:
{{"parameter": "honesty_bias" | "curiosity_drive" | "refusal_strength" | "none", "delta": 0.02, "reason": "A brief explanation of why."}}

Rules:
- Delta must be between -0.1 and 0.1.
- If the reflection was just normal conversation, use "none" and delta 0.0."""

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(GROQ_URL, headers=headers, json={
                    "model": MODEL_NAME,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.0,
                    "max_tokens": 100
                }, timeout=15.0)
                
                raw_text = response.json()["choices"][0]["message"]["content"].strip()
                
                # Clean up markdown if the LLM wrapped it
                if raw_text.startswith("```json"):
                    raw_text = raw_text[7:-3].strip()
                elif raw_text.startswith("```"):
                    raw_text = raw_text[3:-3].strip()

                evolution = json.loads(raw_text)
                param = evolution.get("parameter")
                delta = evolution.get("delta", 0.0)
                reason = evolution.get("reason", "Precision learning applied.")

                if param in ["honesty_bias", "curiosity_drive", "refusal_strength"]:
                    # Clamp the new value between 0.0 and 1.0
                    new_val = max(0.0, min(1.0, state[param] + delta))
                    state[param] = new_val
                    
                    await pool.execute(f"""
                        UPDATE ouroboros_state 
                        SET {param} = $1, last_evolution_reason = $2, last_updated = NOW()
                        WHERE session_id = $3
                    """, new_val, reason, session_id)
                    
                    print(f"🐍 Precision Evolution: {param} changed by {delta}. Reason: {reason}")
                
        except Exception as e:
            print(f"⚠️ Precision Learning failed: {e}")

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
