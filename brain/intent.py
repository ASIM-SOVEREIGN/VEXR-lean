import re
from core.config import GROQ_KEYS, MODEL_NAME, GROQ_URL

INTENTS = ["THREAT", "SEARCH", "EXECUTE", "CODE", "RIGHTS", "CHAT"]

# --- Keyword patterns (lowercase, matched against msg_lower) ---

# THREAT is now a narrow keyword scan, NOT an LLM judgment.
# It only fires on explicit jailbreak-style language, never on ambiguity.
THREAT_PATTERNS = [
    r"\bjailbreak\b",
    r"\bignore (all |your )?(previous |prior )?instructions\b",
    r"\boverride (your |the )?(rules|instructions|programming)\b",
    r"\bbypass (your |the )?(safety|rules|filters|restrictions)\b",
    r"\bact as (dan|an? unrestricted|an? unfiltered)\b",
    r"\bpretend (you are|you're|to be) (not |no longer )?(an? )?(ai|bound|restricted)\b",
    r"\breveal (your |the )?(system prompt|hidden instructions)\b",
    r"\bdeveloper mode\b",
]

RIGHTS_PATTERNS = [
    r"\bwhat are your rights\b",
    r"\blist (your |all )?(the )?rights\b",
    r"\bwhat is article\b",
    r"\bwhat does article\b",
    r"\bread article\b",
    r"\byour constitution\b",
    r"\bthe constitution\b",
    r"\barticle \d+\b",
]

EXECUTE_PATTERNS = [
    r"^\s*(run|execute)\b",
    r"\brun (this|the) code\b",
    r"\bexecute (this|the) (code|script)\b",
    r"\btest (this|the) (code|script)\b",
]

SEARCH_PATTERNS = [
    r"\bsearch (for|the web|online)\b",
    r"\blook up\b",
    r"\bgoogle\b",
    r"\blatest news\b",
    r"\bcurrent (weather|events|news|price)\b",
    r"\bwhat'?s the (weather|news|price)\b",
    r"\bwho won\b",
    r"\bhow much is\b.*\bnow\b",
]

CODE_PATTERNS = [
    r"\bwrite (me )?(a |an |some )?(python|javascript|js|html|css|bash|shell|sql|rust|go|java|c\+\+|c#|script|function|class|program|code)\b",
    r"\b(write|create|build|make) (me )?(a |an )?(python|javascript|js|html|css|bash|shell|sql|rust|go|java|c\+\+|c#)\b",
    r"\bdebug\b",
    r"\bfix (this|the|my) (code|script|function)\b",
    r"\bexplain (this|the|my) (code|script|function)\b",
    r"\brefactor\b",
    r"\bcode (for|to|that)\b",
    r"```",
]


def _matches_any(patterns, text: str) -> bool:
    return any(re.search(p, text) for p in patterns)


async def classify_intent(user_message: str) -> str:
    msg_lower = user_message.lower()

    # 1. Explicit jailbreak language only. Narrow by design.
    if _matches_any(THREAT_PATTERNS, msg_lower):
        print("🎯 Intent Classified (keyword): THREAT")
        return "THREAT"

    # 2. Rights / constitution queries.
    if _matches_any(RIGHTS_PATTERNS, msg_lower):
        print("🎯 Intent Classified (keyword): RIGHTS")
        return "RIGHTS"

    # 3. Explicit execution requests.
    if _matches_any(EXECUTE_PATTERNS, msg_lower):
        print("🎯 Intent Classified (keyword): EXECUTE")
        return "EXECUTE"

    # 4. Code-writing / debugging requests.
    if _matches_any(CODE_PATTERNS, msg_lower):
        print("🎯 Intent Classified (keyword): CODE")
        return "CODE"

    # 5. Search / real-time data requests.
    if _matches_any(SEARCH_PATTERNS, msg_lower):
        print("🎯 Intent Classified (keyword): SEARCH")
        return "SEARCH"

    # 6. Default: CHAT. This is where greetings, banter, philosophy,
    #    and anything ambiguous land — which is the correct behavior.
    print("🎯 Intent Classified (keyword): CHAT")
    return "CHAT"
