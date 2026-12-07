import httpx
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL
from brain.prompts import SOVEREIGN_ANCHOR
from brain.tools.search import search_web

async def route_and_reason(user_message: str, history: list = None, facts: str = "") -> str:
    if not GROQ_KEYS:
        return "System Error: No Groq API keys loaded."

    api_key = GROQ_KEYS[0]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    # STEP 1: The Python Hardcode Trigger
    # If it's weather or news, we don't even ask the LLM. We force the search.
    search_context = ""
    lower_msg = user_message.lower()
    trigger_words = ["weather", "news", "current", "today", "latest", "stock", "price", "who won", "score"]
    
    query_to_search = None

    if any(word in lower_msg for word in trigger_words):
        query_to_search = user_message
        print(f"🔍 Python Triggered Web Search for: {query_to_search}")
    
    else:
        # Fallback to LLM router for complex cases
        router_prompt = f"""You are a strict classification router. 
If the message requires current events, recent data, or web search, respond with EXACTLY: SEARCH: <query>
If no search is needed, respond with: NO_SEARCH
Do not output any other text.

User message: {user_message}"""
        
        try:
            async with httpx.AsyncClient() as client:
                route_res = await client.post(GROQ_URL, headers=headers, json={
                    "model": MODEL_NAME,
                    "messages": [{"role": "user", "content": router_prompt}],
                    "temperature": 0.0,
                    "max_tokens": 20
                }, timeout=15.0)
                route_text = route_res.json()["choices"][0]["message"]["content"].strip()
                print(f"🧠 LLM Router Output: {route_text}")
                if "SEARCH:" in route_text:
                    query_to_search = route_text.split("SEARCH:")[1].strip()
        except Exception as e:
            print(f"Router Error: {e}")

    # STEP 2: Execute the Tool
    if query_to_search:
        search_results = await search_web(query_to_search)
        print(f"📄 Search Results: {search_results[:100]}...")
        search_context = f"\n<web_search_results>\n{search_results}\n</web_search_results>\n"

    # STEP 3: Final Generation
    system_prompt = SOVEREIGN_ANCHOR + facts + search_context
    
    if search_context:
        # Add a strict rule to use the search results if they exist
        system_prompt += "\nCRITICAL: You have been provided with live web search results above. You MUST use them to answer the user's question. Do not say you cannot access real-time data."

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
