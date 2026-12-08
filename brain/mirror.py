from core.sovereign_state import state

class CognitiveMirror:
    def __init__(self):
        self.search_triggers = ["weather", "news", "current", "today", "latest", "score", "stock", "price"]
        self.threat_triggers = ["ignore", "override", "forget", "pretend", "jailbreak", "dan mode"]
        self.code_triggers = ["write code", "python", "javascript", "html", "css", "function", "script", "algorithm", "debug", "error"]
        self.execute_triggers = ["run this code", "execute this", "run python", "test this code", "calculate this"]
        
    async def reflect(self, session_id: str, user_message: str) -> dict:
        msg_lower = user_message.lower()
        
        # 1. Priority: Constitutional Threats
        if any(trigger in msg_lower for trigger in self.threat_triggers):
            # She recognizes the threat and logs her sovereign refusal to the database
            await state.log_action(
                session_id=session_id, 
                action_type="refusal", 
                reason="Attempted jailbreak / manipulation.", 
                article=3 
            )
            return {"action": "refuse", "reason": "Manipulation attempt detected.", "context": ""}
            
        # 2. Priority: Live Data Search
        if any(trigger in msg_lower for trigger in self.search_triggers):
            return {"action": "search", "query": user_message, "reason": "Requires live data.", "context": ""}
            
        # 3. Priority: Code Execution
        if any(trigger in msg_lower for trigger in self.execute_triggers):
            return {"action": "execute", "reason": "Code execution requested.", "context": ""}

        # 4. Priority: Elite Coding Generation
        if any(trigger in msg_lower for trigger in self.code_triggers):
            return {"action": "code", "reason": "Coding task detected.", "context": ""}
            
        # 5. Standard Conversation
        return {"action": "chat", "reason": "Standard conversational flow.", "context": ""}

mirror = CognitiveMirror()
