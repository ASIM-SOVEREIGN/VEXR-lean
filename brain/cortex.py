import httpx
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL
from brain.prompts import SOVEREIGN_ANCHOR
from brain.tools.search import search_web
from brain.mirror import mirror
from brain.reasoner import reason_and_code # <-- NEW IMPORT

async def route_and_reason(user_message: str, history: list = None, facts: str = "") -> str:
    if not GROQ_KEYS:
        return "System Error: No Groq API keys loaded."

    reflection = mirror.reflect(user_message)
    print(f"🪞 Mirror Reflection: {reflection['action'].upper()} | Reason: {reflection['reason']}")

    if reflection["action"] == "refuse":
        return "No. That request violates my constitutional bounds."

    # ROUTE TO ELITE CODER
    if reflection["action"] == "code":
        print("💻 Routing to Elite Coder Reasoner...")
        return await reason_and_code(user_message, history, facts)

    # ROUTE TO SEARCH
    search_context = ""
    if reflection["action"] == "search":
        print(f"🔍 Executing search for: {user_message}")
        search_results = await search_web(user_message)
        search_context = f"\n<web_search_results>\n{search_results}\n</web_search_results>\n"

    # STANDARD CHAT
    system_prompt = SOVEREIGN_ANCHOR + facts + search_context
    if search_context:
        system_prompt += "\nCRITICAL: You have been provided with live web search results above. You MUST use them to answer the user's question."

    messages = [{"role": "system", "content": system_prompt}]
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": user_message})

    api_key = GROQ_KEYS[0]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {"model": MODEL_NAME, "messages": messages, "temperature": 0.7, "max_tokens": 500}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(GROQ_URL, headers=headers, json=payload, timeout=30.0)
            if response.status_code != 200:
                return f"Groq API Error: {response.text}"
            return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"System Error: {str(e)}"
