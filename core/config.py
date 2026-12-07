import os

GROQ_KEYS = []
for i in range(1, 14):
    key = os.environ.get(f"GROQ_API_KEY_{i}")
    if key:
        GROQ_KEYS.append(key)

MODEL_NAME = "openai/gpt-oss-120b"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
