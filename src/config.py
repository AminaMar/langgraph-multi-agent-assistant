from langchain_groq import ChatGroq

# Tried in order: the first model that answers is used.
MODELS = [
    "llama-3.3-70b-versatile",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "llama-3.1-8b-instant",
]


def get_llm() -> ChatGroq:
    """Return the first available Groq model (needs GROQ_API_KEY in the environment)."""
    for name in MODELS:
        try:
            llm = ChatGroq(model=name, temperature=0, max_retries=3)
            llm.invoke("Say hi in one word.")
            print(f"✅ Using model: {name}")
            return llm
        except Exception as e:  # rate limit, unknown model, ...
            print(f"❌ {name}: {str(e)[:100]}")
    raise RuntimeError("No Groq model available. Check GROQ_API_KEY or retry later.")
