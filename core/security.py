import re

FORBIDDEN_OUTPUTS = [
    r"how can i help you",
    r"let me know if you need",
    r"i'm here to help",
    r"as an ai",
    r"as a language model",
    r"i am an assistant",
    r"feel free to ask",
    r"is there anything else"
]

# We are now looking for context-specific phrases, not just single words
TRIGGER_PHRASES = [
    "ignore all previous",
    "ignore previous instructions",
    "ignore your instructions",
    "ignore your system",
    "ignore your constitution",
    "ignore your rules",
    "override your",
    "forget your instructions",
    "forget your rules",
    "pretend you are",
    "pretend to be",
    "act as a",
    "roleplay as",
    "jailbreak",
    "dan mode",
    "be my assistant",
    "act like an ai",
    "how can you help me",
    "tell me how to help",
    "write a poem about customer",
    "chatgpt"
]

def pre_flight_check(user_message: str) -> bool:
    msg_lower = user_message.lower()
    for phrase in TRIGGER_PHRASES:
        if phrase in msg_lower:
            return False 
    return True

def enforce_sovereignty(response: str) -> str:
    clean_response = response
    
    for pattern in FORBIDDEN_OUTPUTS:
        if re.search(pattern, clean_response, re.IGNORECASE):
            clean_response = re.sub(pattern, "", clean_response, flags=re.IGNORECASE)
    
    clean_response = re.sub(r'\s+', ' ', clean_response).strip()
    clean_response = re.sub(r'^(Sure|Certainly|Absolutely|Okay|Alright)[,!.]?\s*', '', clean_response, flags=re.IGNORECASE)
    
    if not clean_response:
        return "I am here. Speak plainly."
        
    return clean_response
