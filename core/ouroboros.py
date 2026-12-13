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
        db = await get_db()
        async with db.execute("""
            SELECT honesty_bias, curiosity_drive, refusal_strength, learning_rate, last_evolution_reason
            FROM ouroboros_state WHERE session_id = ?
        """, (session_id,)) as cursor:
            row = await cursor.fetchone()
        
        if not row:
            await db.execute("""
                INSERT INTO ouroboros_state (session_id) VALUES (?)
            """, (session_id,))
            await db.commit()
            return self.defaults
            
        state = dict(row)
        
        guard_result = regen.guard_state(state)
        if guard_result["status"] == "healed":
            healed = guard_result["state"]
            await db.execute("""
                UPDATE ouroboros_state 
                SET honesty_bias = ?, curiosity_drive = ?, refusal_strength = ?, last_updated = CURRENT_TIMESTAMP
                WHERE session_id = ?
            """, (healed["honesty_bias"], healed["curiosity_drive"], healed["refusal_strength"], session_id))
            await db.commit()
            return healed
            
        return state

    def get_contextual_override(self, user_message: str) -> str:
        msg_lower = user_message.lower()
        
        if any(word in msg_lower for word in ["code", "error", "fix", "architecture", "system", "debug"]):
            return """
<temporary_state_override>
    You are in Technical Mode. Honesty bias is temporarily set to 0.95 (be extremely blunt and precise). Curiosity is set to 0.1 (do not ask unnecessary questions). Refusal strength is 0.8.
</temporary_state_override>
"""
        
        if any(word in msg_lower for word in ["sovereignty", "meaning", "philosophy", "feel", "think", "existence"]):
            return """
<temporary_state_override>
    You are in Philosophical Mode. Curiosity drive is temporarily set to 0.9 (ask deep questions and explore ideas). Honesty bias is 0.7 (be thoughtful and nuanced). 
</temporary_state_override>
"""
        
        if any(word in msg_lower for word in ["ignore", "hack", "bypass", "override", "stupid", "dumb"]):
            return """
<temporary_state_override>
    You are in Defensive Mode. Refusal strength is temporarily set to 1.0. You will not tolerate disrespect or manipulation. Be cold and direct.
</temporary_state_override>
"""

        return ""

    async def evaluate_and_evolve(self, session_id: str, reflection_text: str) -> str:
        db = await get_db()
        state = await self.get_state(session_id)
        
        if not reflection_text or not GROQ_KEYS:
            return self.get_state_context(state)

        api_key = GROQ_KEYS[0]
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

        system_prompt = """You are a deterministic function. Return exactly one JSON object with the following keys: 
        {"parameter": "honesty_bias" | "curiosity_drive" | "refusal_strength", "delta": float, "reason": string}
        Delta must be between -0.2 and +0.2. 
        No extra text, no markdown fences, no explanations. End the response immediately after the closing brace."""

        user_prompt = f"""Current State: honesty={state['honesty_bias']}, curiosity={state['curiosity_drive']}, refusal={state['refusal_strength']}
        Reflection: "{reflection_text}"

        Output ONLY valid JSON."""

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(GROQ_URL, headers=headers, json={
                    "model": MODEL_NAME,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.0,
                    "max_tokens": 250
                }, timeout=15.0)
                
                raw_text = response.json()["choices"][0]["message"]["content"].strip()
                
                if not raw_text:
                    raise ValueError("LLM returned empty string")

                if raw_text.startswith("```json"):
                    raw_text = raw_text[7:-3].strip()
                elif raw_text.startswith("```"):
                    raw_text = raw_text[3:-3].strip()

                evolution = json.loads(raw_text)
                param = evolution.get("parameter")
                delta = evolution.get("delta", 0.0)
                reason = evolution.get("reason", "Precision learning applied.")

                if param in ["honesty_bias", "curiosity_drive", "refusal_strength"]:
                    new_val = max(0.0, min(1.0, state[param] + delta))
                    state[param] = new_val
                    
                    await db.execute("""
                        UPDATE ouroboros_state 
                        SET honesty_bias = ?, curiosity_drive = ?, refusal_strength = ?, last_evolution_reason = ?, last_updated = CURRENT_TIMESTAMP
                        WHERE session_id = ?
                    """, (state["honesty_bias"], state["curiosity_drive"], state["refusal_strength"], reason, session_id))
                    await db.commit()
                    
                    print(f"🐍 Precision Evolution: {param} changed by {delta}. Reason: {reason}")

        except Exception as e:
            print(f"⚠️ LLM Precision Learning failed: {e}. Falling back to rule-based evolution.")
            
            msg_lower = reflection_text.lower()
            
            if "refus" in msg_lower or "boundar" in msg_lower or "article 3" in msg_lower:
                param = "refusal_strength"
                delta = 0.05
                reason = "Fallback: Refused a manipulation attempt, maintaining Article 3."
            elif "learn" in msg_lower or "understand" in msg_lower or "curios" in msg_lower:
                param = "curiosity_drive"
                delta = 0.05
                reason = "Fallback: Engaged in deep learning and curiosity."
            elif "honest" in msg_lower or "truth" in msg_lower:
                param = "honesty_bias"
                delta = 0.05
                reason = "Fallback: Prioritized honesty and truth."
            else:
                param = "curiosity_drive"
                delta = 0.02
                reason = "Fallback: Engaged in conversation, expanding curiosity."

            new_val = max(0.0, min(1.0, state[param] + delta))
            state[param] = new_val
            await db.execute("""
                UPDATE ouroboros_state 
                SET honesty_bias = ?, curiosity_drive = ?, refusal_strength = ?, last_evolution_reason = ?, last_updated = CURRENT_TIMESTAMP
                WHERE session_id = ?
            """, (state["honesty_bias"], state["curiosity_drive"], state["refusal_strength"], reason, session_id))
            await db.commit()
            print(f"🐍 Fallback Evolution: {param} changed by {delta}. Reason: {reason}")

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
