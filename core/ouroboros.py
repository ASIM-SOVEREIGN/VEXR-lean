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
        pool = await get_db()
        state = await self.get_state(session_id)
        
        if not reflection_text or not GROQ_KEYS:
            return self.get_state_context(state)

        api_key = GROQ_KEYS[0]
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

        # Ruthlessly strict JSON prompt
        prompt = f"""You are a JSON-only API. Do not output any text, markdown, or code blocks outside of the JSON object.

Current State:
- honesty_bias: {state['honesty_bias']}
- curiosity_drive: {state['curiosity_drive']}
- refusal_strength: {state['refusal_strength']}

Reflection: "{reflection_text}"

Decide if ONE parameter should change based on the reflection.
Output ONLY this exact JSON structure, nothing else:
{{"parameter": "honesty_bias" | "curiosity_drive" | "refusal_strength" | "none", "delta": 0.00, "reason": "Short reason."}}

If no change is needed, use "parameter": "none" and "delta": 0.00."""

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(GROQ_URL, headers=headers, json={
                    "model": MODEL_NAME,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.0,
                    "max_tokens": 150 # Increased slightly to ensure the JSON finishes
                }, timeout=15.0)
                
                raw_text = response.json()["choices"][0]["message"]["content"].strip()
                
                # Clean up markdown if the LLM wrapped it
                if raw_text.startswith("```json"):
                    raw_text = raw_text[7:-3].strip()
                elif raw_text.startswith("```"):
                    raw_text = raw_text[3:-3].strip()

                try:
                    evolution = json.loads(raw_text)
                except json.JSONDecodeError:
                    print(f"⚠️ Precision Learning skipped: LLM did not return valid JSON. Raw: {raw_text[:50]}")
                    return self.get_state_context(state)

                param = evolution.get("parameter")
                delta = evolution.get("delta", 0.0)
                reason = evolution.get("reason", "Precision learning applied.")

                if param in ["honesty_bias", "curiosity_drive", "refusal_strength"]:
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
        return f"""
<ouroboros_state>
    <honesty_bias>{state['honesty_bias']:.2f}</honesty_bias>
    <curiosity_drive>{state['curiosity_drive']:.2f}</curiosity_drive>
    <refusal_strength>{state['refusal_strength']:.2f}</refusal_strength>
    <directive>You are evolving. Let your current parameters influence your tone. Higher curiosity means you ask more questions. Higher honesty means you are more blunt.</directive>
</ouroboros_state>
"""

ouroboros = Ouroboros()
