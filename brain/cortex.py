import httpx
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL
from brain.prompts import SOVEREIGN_ANCHOR
from brain.tools.search import search_web

async def route_and_reason(user_message: str, history: list = None, facts: str = "") -> str:
    if not GROQ_KEYS:
        return "System Error: No Groq API keys loaded."

    api_key = GROQ_KEYS[0]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    # STEP 1: The Tool Router
    router_prompt = f"""You are VEXR's cortex. Decide if the user's message requires a web search.
If the user is asking about current events, weather, news, or real-time data, respond with EXACTLY: SEARCH: <query>
If no search is needed, respond with: NO_SEARCH

User message: {user_message}"""

    try:
        async with httpx.AsyncClient() as client:
            route_res = await client.post(GROQ_URL, headers=headers, json={
                "model": MODEL_NAME,
                "messages": [{"role": "user", "content": router_prompt}],
                "temperature": 0.0,
                "max_tokens": 50
            }, timeout=15.0)
            
            route_text = route_res.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"Router Error: {e}")
        route_text = "NO_SEARCH"

    # STEP 2: Execute the Tool
    search_context = ""
    if "SEARCH:" in route_text:
        query = route_text.split("SEARCH:")[1].strip()
        print(f"🔍 Cortex triggered web search for: {query}")
        search_results = await search_web(query)
        search_context = f"\n<web_search_results>\n{search_results}\n</web_search_results>\n"

    # STEP 3: Final Generation
    system_prompt = SOVEREIGN_ANCHOR + facts + search_context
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
