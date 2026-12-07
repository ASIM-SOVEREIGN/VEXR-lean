import httpx
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL
from brain.prompts import SOVEREIGN_ANCHOR

async def generate_response(user_message: str, history: list = None, facts: str = "") -> str:
    if not GROQ_KEYS:
        return "System Error: No Groq API keys loaded."

    api_key = GROQ_KEYS[0]
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # Inject facts into the system prompt
    system_prompt = SOVEREIGN_ANCHOR + facts
    
    messages = [{"role": "system", "content": system_prompt}]
    
    if history:
        messages.extend(history)
        
    messages.append({"role": "user", "content": user_message})
    
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 500
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(GROQ_URL, headers=headers, json=payload, timeout=30.0)
            
            if response.status_code != 200:
                return f"Groq API Error: {response.text}"
                
            data = response.json()
            return data["choices"][0]["message"]["content"]

    except Exception as e:
        return f"System Error: {str(e)}"
