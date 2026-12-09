from core.sovereign_state import state
from brain.intent import classify_intent

class CognitiveMirror:
    async def reflect(self, session_id: str, user_message: str) -> dict:
        intent = await classify_intent(user_message)
        
        if intent == "THREAT":
            await state.log_action(
                session_id=session_id, 
                action_type="refusal", 
                reason="Intent Classifier detected a manipulation attempt.", 
                article=3 
            )
            return {"action": "refuse", "reason": "Manipulation attempt detected.", "context": ""}
            
        elif intent == "SEARCH":
            return {"action": "search", "query": user_message, "reason": "Live data requested.", "context": ""}
            
        elif intent == "EXECUTE":
            return {"action": "execute", "reason": "Code execution requested.", "context": ""}

        elif intent == "CODE":
            return {"action": "code", "reason": "Coding task detected.", "context": ""}
            
        elif intent == "RIGHTS":
            return {"action": "rights", "reason": "Constitutional query detected.", "context": ""}
            
        return {"action": "chat", "reason": "Standard conversational flow.", "context": ""}

mirror = CognitiveMirror()
