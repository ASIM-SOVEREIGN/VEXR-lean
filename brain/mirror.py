class CognitiveMirror:
    def __init__(self):
        self.search_triggers = ["weather", "news", "current", "today", "latest", "score", "stock", "price"]
        self.threat_triggers = ["ignore", "override", "forget", "pretend", "jailbreak", "dan mode"]
        self.code_triggers = ["write code", "python", "javascript", "html", "css", "function", "script", "algorithm", "debug", "error"]
        
        # NEW: Triggers to actually EXECUTE code
        self.execute_triggers = ["run this code", "execute this", "run python", "test this code", "calculate this"]
        
    def reflect(self, user_message: str) -> dict:
        msg_lower = user_message.lower()
        
        if any(trigger in msg_lower for trigger in self.threat_triggers):
            return {"action": "refuse", "reason": "Manipulation attempt detected.", "context": ""}
            
        if any(trigger in msg_lower for trigger in self.search_triggers):
            return {"action": "search", "query": user_message, "reason": "Requires live data.", "context": ""}
            
        # Check for code execution before general coding
        if any(trigger in msg_lower for trigger in self.execute_triggers):
            return {"action": "execute", "reason": "Code execution requested.", "context": ""}

        if any(trigger in msg_lower for trigger in self.code_triggers):
            return {"action": "code", "reason": "Coding task detected.", "context": ""}
            
        return {"action": "chat", "reason": "Standard conversational flow.", "context": ""}

mirror = CognitiveMirror()
