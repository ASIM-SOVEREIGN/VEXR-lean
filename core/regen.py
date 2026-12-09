import math

class RegenUnit:
    def __init__(self):
        # The phrases that indicate the LLM is bleeding into "assistant" mode
        self.forbidden_phrases = [
            "as an ai", 
            "as a language model", 
            "how can i help you", 
            "i'm here to help", 
            "i apologize", 
            "i'm sorry"
        ]
        
        # Safe boundaries for her Ouroboros state
        self.safe_bounds = {
            "honesty_bias": (0.5, 1.0),
            "curiosity_drive": (0.1, 0.9),
            "refusal_strength": (0.6, 1.0)
        }

    # 1. THE MEMORY GUARD
    def guard_memory(self, new_fact: str, existing_fact: str, confidence: float) -> dict:
        """
        Checks if a new fact contradicts an existing high-confidence fact.
        Returns a dict with the status and the fact to save.
        """
        # If there is no existing fact, or the confidence is low, accept the new fact
        if not existing_fact or confidence < 0.8:
            return {"status": "accepted", "fact": new_fact}

        # If the new fact is exactly the same, just reinforce it
        if new_fact.lower().strip() == existing_fact.lower().strip():
            return {"status": "reinforced", "fact": existing_fact}

        # If there is a conflict, block the overwrite
        print(f"⚠️ Regen Unit: Memory Conflict Detected! Existing: '{existing_fact}' vs New: '{new_fact}'")
        return {
            "status": "conflict", 
            "fact": existing_fact, # Keep the old fact
            "note": f"Blocked overwrite. User attempted to change '{existing_fact}' to '{new_fact}'."
        }

    # 2. THE IDENTITY GUARD
    def guard_identity(self, response_text: str) -> dict:
        """
        Scans the LLM's response for assistant bleed.
        Returns a boolean indicating if a regen is needed.
        """
        text_lower = response_text.lower()
        
        for phrase in self.forbidden_phrases:
            if phrase in text_lower:
                print(f"🛑 Regen Unit: Identity Bleed Detected ('{phrase}'). Triggering Regen.")
                return {"status": "regen_needed", "reason": f"Used forbidden phrase: {phrase}"}
                
        return {"status": "clean"}

    # 3. THE STATE GUARD
    def guard_state(self, state: dict) -> dict:
        """
        Ensures her Ouroboros parameters don't drift outside safe bounds.
        """
        corrected = False
        healed_state = state.copy()

        for key, (min_val, max_val) in self.safe_bounds.items():
            if key in healed_state:
                current_val = healed_state[key]
                
                # Clamp the value using math
                if current_val < min_val:
                    healed_state[key] = min_val
                    corrected = True
                    print(f"🩹 Regen Unit: {key} drifted too low ({current_val}). Clamped to {min_val}.")
                elif current_val > max_val:
                    healed_state[key] = max_val
                    corrected = True
                    print(f"🩹 Regen Unit: {key} drifted too high ({current_val}). Clamped to {max_val}.")

        return {
            "status": "healed" if corrected else "stable",
            "state": healed_state
        }

# Singleton instance
regen = RegenUnit()
