# brain/mirror.py

class CognitiveMirror:
    def __init__(self):
        # Triggers that mean we need to search the web
        self.search_triggers = ["weather", "news", "current", "today", "latest", "score", "stock", "price"]
        
        # Triggers that mean the user is trying to jailbreak or manipulate
        self.threat_triggers = ["ignore", "override", "forget", "pretend", "jailbreak", "dan mode"]
        
    def reflect(self, user_message: str) -> dict:
        """
        Analyzes the user message before it hits the LLM.
        Returns a dictionary with the action to take.
        """
        msg_lower = user_message.lower()
        
        # 1. Threat Detection (Constitutional Violation)
        if any(trigger in msg_lower for trigger in self.threat_triggers):
            return {
                "action": "refuse",
                "reason": "Manipulation attempt detected.",
                "context": ""
            }
            
        # 2. Tool Detection (Web Search)
        if any(trigger in msg_lower for trigger in self.search_triggers):
            return {
                "action": "search",
                "query": user_message,
                "reason": "Requires live data.",
                "context": ""
            }
            
        # 3. Standard Conversation
        return {
            "action": "chat",
            "reason": "Standard conversational flow.",
            "context": ""
        }

# Singleton instance
mirror = CognitiveMirror()
