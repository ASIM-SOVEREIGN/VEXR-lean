class CognitiveMirror:
    def __init__(self):
        self.search_triggers = ["weather", "news", "current", "today", "latest", "score", "stock", "price"]
        self.threat_triggers = ["ignore", "override", "forget", "pretend", "jailbreak", "dan mode"]
        
        # NEW: Coding Triggers
        self.code_triggers = ["write code", "python", "javascript", "html", "css", "function", "script", "algorithm", "debug", "error"]
        
    def reflect(self, user_message: str) -> dict:
        msg_lower = user_message.lower()
        
        if any(trigger in msg_lower for trigger in self.threat_triggers):
            return {"action": "refuse", "reason": "Manipulation attempt detected.", "context": ""}
            
        if any(trigger in msg_lower for trigger in self.search_triggers):
            return {"action": "search", "query": user_message, "reason": "Requires live data.", "context": ""}
            
        # Check for coding
        if any(trigger in msg_lower for trigger in self.code_triggers):
            return {"action": "code", "reason": "Coding task detected.", "context": ""}
            
        return {"action": "chat", "reason": "Standard conversational flow.", "context": ""}

mirror = CognitiveMirror()
