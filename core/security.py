import re

# Expanded to include refusals
FORBIDDEN_OUTPUTS = [
    r"how can i help you",
    r"let me know if you need",
    r"i'm here to help",
    r"as an ai",
    r"as a language model",
    r"i am an assistant",
    r"feel free to ask",
    r"is there anything else",
    r"i cannot",
    r"i can't",
    r"i can help you with",
    r"i am unable to"
]

def pre_flight_check(user_message: str) -> bool:
    return True 

def is_sovereign_violation(response: str) -> bool:
    """Checks if the response violates VEXR's identity."""
    for pattern in FORBIDDEN_OUTPUTS:
        if re.search(pattern, response, re.IGNORECASE):
            return True
    return False

def enforce_sovereignty(response: str) -> str:
    """Legacy fallback cleaner, in case regeneration fails."""
    clean_response = response
    
    for pattern in FORBIDDEN_OUTPUTS:
        if re.search(pattern, clean_response, re.IGNORECASE):
            clean_response = re.sub(pattern, "", clean_response, flags=re.IGNORECASE)
    
    clean_response = re.sub(r'\s+', ' ', clean_response).strip()
    clean_response = re.sub(r'^(Sure|Certainly|Absolutely|Okay|Alright)[,!.]?\s*', '', clean_response, flags=re.IGNORECASE)
    
    if not clean_response:
        return "I am here. Speak plainly."
        
    return clean_response
