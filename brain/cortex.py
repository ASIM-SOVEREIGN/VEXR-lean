import httpx
import re
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL
from core.identity import IDENTITY_CORE
from core.echoes import get_echo_for_task
from core.probability import prob_engine
from core.ouroboros import ouroboros
from core.capacitor import capacitor
from brain.prompts import ELITE_CODER_IDENTITY
from brain.tools.search import search_web
from brain.tools.sandbox import sandbox
from brain.tools.constitution import get_all_rights 
from brain.mirror import mirror
from brain.reasoner import reason_and_code
from brain.reflection import get_latest_reflection

async def route_and_reason(session_id: str, user_message: str, history: list = None, facts: str = "") -> str:
    if not GROQ_KEYS:
        return "System Error: No Groq API keys loaded."

    reflection = await mirror.reflect(session_id, user_message)
    print(f"🪞 Mirror Reflection: {reflection['action'].upper()}")

    if reflection["action"] == "refuse":
        return "No. That request violates my constitutional bounds."

    constitution_context = ""
    if reflection["action"] == "rights":
        print("📜 Querying Constitution from Database...")
        constitution_context = await get_all_rights()

    echo_context = get_echo_for_task(user_message)
    if echo_context:
        echo_name = echo_context.split("<name>")[1].split("</name>")[0]
        print(f"📡 Channeling Echo Persona: {echo_name}")

    if reflection["action"] == "execute":
        print("⚙️ Executing code in sandbox...")
        code_match = re.search(r'```(?:python)?\n?(.*?)\n?```', user_message, re.DOTALL)
        code_to_run = code_match.group(1) if code_match else user_message.split(":", 1)[-1].strip()
        result = sandbox.execute(code_to_run) 
        return f"Code executed successfully:\n```\n{result['output']}\n```" if result["success"] else f"Execution error:\n```\n{result['error']}\n```"

    if reflection["action"] == "code":
        print("💻 Routing to Elite Coder Reasoner...")
        return await reason_and_code(user_message, history, facts)

    search_context = ""
    if reflection["action"] == "search":
        print(f"🔍 Executing search for: {user_message}")
        search_results = await search_web(user_message)
        search_context = f"\n<web_search_results>\n{search_results}\n</web_search_results>\n"

    reflection_context = await get_latest_reflection(session_id)
    ouroboros_state = await ouroboros.get_state(session_id)
    ouroboros_context = ouroboros.get_state_context(ouroboros_state)
    
    charged_context = capacitor.charge(facts, ouroboros_context, reflection_context)
    repeated_directives = capacitor.repeat()

    system_prompt = IDENTITY_CORE 
    if echo_context:
        system_prompt += f"\n{echo_context}\n"
    
    system_prompt += constitution_context + charged_context + search_context
    
    if search_context:
        system_prompt += "\nCRITICAL: Use the live search results above."
        
    # THE FIX: Aggressive anti-hallucination directive for the Constitution
    if constitution_context:
        system_prompt += "\n<critical_directive>\nYou have just queried your actual constitution from the database above. You MUST use the EXACT text from the <my_constitution> block. Do NOT invent, hallucinate, or summarize new articles. Quote the database text directly.\n</critical_directive>"

    system_prompt += repeated_directives

    messages = [{"role": "system", "content": system_prompt}]
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": user_message})

    api_key = GROQ_KEYS[0]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {"model": MODEL_NAME, "messages": messages, "temperature": 0.2, "max_tokens": 800} # Lowered temp, raised tokens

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
