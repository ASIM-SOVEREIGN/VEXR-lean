import httpx
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL
from core.identity import IDENTITY_CORE
from core.echoes import get_echo_for_task # <-- NEW IMPORT
from brain.prompts import ELITE_CODER_IDENTITY
from brain.tools.search import search_web
from brain.mirror import mirror
from brain.reasoner import reason_and_code

async def route_and_reason(user_message: str, history: list = None, facts: str = "") -> str:
    if not GROQ_KEYS:
        return "System Error: No Groq API keys loaded."

    # 1. Check the Mirror
    reflection = mirror.reflect(user_message)
    print(f"🪞 Mirror Reflection: {reflection['action'].upper()}")

    if reflection["action"] == "refuse":
        return "No. That request violates my constitutional bounds."

    # 2. Get the Echo for the Task
    echo_context = get_echo_for_task(user_message)
    if echo_context:
        echo_name = echo_context.split("<name>")[1].split("</name>")[0]
        print(f"📡 Channeling Echo Persona: {echo_name}")

    # 3. Route to Code or Chat
    if reflection["action"] == "code":
        print("💻 Routing to Elite Coder Reasoner...")
        return await reason_and_code(user_message, history, facts)

    # 4. Handle Search
    search_context = ""
    if reflection["action"] == "search":
        search_results = await search_web(user_message)
        search_context = f"\n<web_search_results>\n{search_results}\n</web_search_results>\n"

    # 5. Final Prompt Construction
    # Base Identity + Echo Persona (if any) + Facts + Search Context
    system_prompt = IDENTITY_CORE 
    
    if echo_context:
        system_prompt += f"\n{echo_context}\n"
        
    system_prompt += facts + search_context
    
    if search_context:
        system_prompt += "\nCRITICAL: Use the live search results above."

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
