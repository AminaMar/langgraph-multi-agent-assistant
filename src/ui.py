import gradio as gr

from src.utils import text

EXAMPLES = [
    "Hello! What can you do?",
    "What is 15% of 2400?",
    "Who was Ibn Khaldun?",
    "What's the weather in Tlemcen? Convert the temperature to Fahrenheit.",
    "Find the current Bitcoin price and compute the cost of 3 Bitcoin.",
]


def build_ui(graph):
    """One chat box, no agent selector: the graph's router chooses the agents automatically."""

    def chat(message, history):
        try:
            context = "\n".join(f"{m['role']}: {text(m['content'])}" for m in history[-4:])
            question = (f"Conversation context:\n{context}\n\nCurrent question: {message}"
                        if context else message)
            state = graph.invoke({"question": question, "trace": [],
                                  "info_result": "", "maths_result": ""})
            return f"{state['answer']}\n\n---\n🔀 *{' → '.join(state['trace'])}*"
        except Exception as e:
            return f"⚠️ Error: {str(e)[:300]}"

    options = dict(
        fn=chat,
        title="🤖 Multi-Agent Assistant (LangChain + LangGraph)",
        description=("Just ask anything. A **router** decides automatically which agent answers: "
                     "🧮 Maths, 🌍 Info, both in sequence, or plain chat. "
                     "The path taken is shown under each answer."),
        examples=EXAMPLES,
    )
    try:
        return gr.ChatInterface(type="messages", **options)   # Gradio 5.x
    except TypeError:
        return gr.ChatInterface(**options)                    # Gradio 6+ (messages is the default)
