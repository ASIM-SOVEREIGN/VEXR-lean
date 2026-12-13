# We no longer need a list of API keys.
# The local llama.cpp server runs without authentication.
GROQ_KEYS = ["local_no_key_needed"] 

# We point to the local loopback address instead of Groq's API
MODEL_NAME = "local-model" # llama.cpp ignores this, but the payload needs a string
GROQ_URL = "http://127.0.0.1:8080/v1/chat/completions"
