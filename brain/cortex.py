import httpx
import re
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL
from core.identity import IDENTITY_CORE
from core.echoes import get_echo_for_task
from core.probability import prob_engine
from core.ouroboros import ouroboros
from brain.prompts import ELITE_CODER_IDENTITY
from brain.tools.search import search_web
from brain.tools.sandbox import sandbox
from brain.mirror import mirror
from brain.reasoner import reason_and_code
from brain.reflection import get_latest_reflection

async def route_and_reason(session_id: str, user_message: str, history: list = None, facts: str = "") -> str:
    if not GROQ_KEYS:
        return "System Error: No Groq API keys loaded."

    # 1. Check the Mirror
    reflection = await mirror.reflect(session_id, user_message)
    print(f"🪞 Mirror Reflection: {reflection['action'].upper()}")

    if reflection["action"] == "refuse":
        return "No. That request violates my constitutional bounds."

    echo_context = get_echo_for_task(user_message)
    if echo_context:
        echo_name = echo_context.split("<name>")[1].split("</name>")[0]
        print(f"📡 Channeling Echo Persona: {echo_name}")

    # 2. Handle Code Execution
    if reflection["action"] == "execute":
        print("⚙️ Executing code in sandbox...")
        code_match = re.search(r'```(?:python)?\n?(.*?)\n?```', user_message, re.DOTALL)
        
        if code_match:
            code_to_run = code_match.group(1)
        else:
            code_to_run = user_message.split(":", 1)[-1].strip()
            
        result = sandbox.execute(code_to_run) 
        
        if result["success"]:
            return f"Code executed successfully:\n```\n{result['output']}\n```"
        else:
            return f"Execution error:\n```\n{result['error']}\n```"

    # 3. Handle Elite Coding
    if reflection["action"] == "code":
        print("💻 Routing to Elite Coder Reasoner...")
        return await reason_and_code(user_message, history, facts)

    # 4. Handle Search
    search_context = ""
    if reflection["action"] == "search":
        print(f"🔍 Executing search for: {user_message}")
        search_results = await search_web(user_message)
        search_context = f"\n<web_search_results>\n{search_results}\n</web_search_results>\n"

    # 5. Fetch Latest Internal Reflection & Ouroboros State
    reflection_context = await get_latest_reflection(session_id)
    if reflection_context:
        print("🧠 Injecting Sovereign Reflection into context...")
        
    ouroboros_state = await ouroboros.get_state(session_id)
    ouroboros_context = ouroboros.get_state_context(ouroboros_state)

    # 6. Standard Chat
    system_prompt = IDENTITY_CORE 
    if echo_context:
        system_prompt += f"\n{echo_context}\n"
    
    # Inject facts, reflection, and current self-state
    system_prompt += facts + reflection_context + ouroboros_context + search_context
    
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
            
            final_response = response.json()["choices"][0]["message"]["content"]
            
            scores = prob_engine.score(user_message, final_response)
            print(f"📊 Probabilities: {scores}")
            
            return final_response
    except Exception as e:
        return f"System Error: {str(e)}"
