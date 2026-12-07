import httpx
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL
from brain.prompts import SOVEREIGN_ANCHOR

async def generate_response(user_message: str) -> str:
    if not GROQ_KEYS:
        return "System Error: No Groq API keys loaded."

    api_key = GROQ_KEYS[0]
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": SOVEREIGN_ANCHOR},
            {"role": "user", "content": user_message}
        ],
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
