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

def pre_flight_check(user_message: str) -> bool:
    # We are letting the Intent Classifier handle threats now.
    # This function just passes everything through to the LLM.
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
