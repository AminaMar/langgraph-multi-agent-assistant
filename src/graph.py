import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

from src.utils import text

ROUTER_PROMPT = """Classify the CURRENT user question into exactly ONE word:
- CHAT  : greetings, small talk, questions about you (the assistant)
- MATHS : calculations, unit conversions, statistics only
- INFO  : factual knowledge, news, prices, weather, date/time only
- BOTH  : needs INFO first and then MATHS (e.g. weather, then convert the temperature)

{question}

Answer with exactly one word: CHAT, MATHS, INFO or BOTH."""


class State(TypedDict):
    question: str
    route: str                                # "chat" | "maths" | "info" | "both"
    info_result: str
    maths_result: str
    answer: str
    trace: Annotated[list, operator.add]      # each node APPENDS its step


def build_graph(llm, agent_maths, agent_info):
    """Router → (Info and/or Maths agent | Chat) → Synthesis. The router picks the path automatically."""

    def router(state: State):
        choice = text(llm.invoke(ROUTER_PROMPT.format(question=state["question"])).content).upper()
        route = ("both" if "BOTH" in choice else "maths" if "MATHS" in choice
                 else "chat" if "CHAT" in choice else "info")
        return {"route": route, "trace": [f"Router ({route})"]}

    def info(state: State):
        r = agent_info.invoke({"messages": [{"role": "user", "content": state["question"]}]})
        return {"info_result": text(r["messages"][-1].content), "trace": ["Info agent"]}

    def maths(state: State):
        question = state["question"]
        if state.get("info_result"):               # chained after the Info agent
            question += f"\n\nInformation already found: {state['info_result']}"
        r = agent_maths.invoke({"messages": [{"role": "user", "content": question}]})
        return {"maths_result": text(r["messages"][-1].content), "trace": ["Maths agent"]}

    def chat(state: State):
        reply = llm.invoke([("system", "You are a friendly assistant. Reply in the user's language."),
                            ("user", state["question"])])
        return {"answer": text(reply.content), "trace": ["Chat"]}

    def synthesize(state: State):
        if state["route"] == "info":
            answer = state["info_result"]
        elif state["route"] == "maths":
            answer = state["maths_result"]
        else:
            prompt = (f"Question: {state['question']}\n\nInfo: {state['info_result']}\n\n"
                      f"Maths: {state['maths_result']}\n\n"
                      "Write a clear final answer in the same language as the question.")
            answer = text(llm.invoke(prompt).content)
        return {"answer": answer, "trace": ["Synthesis"]}

    g = StateGraph(State)
    g.add_node("router", router)
    g.add_node("info", info)
    g.add_node("maths", maths)
    g.add_node("chat", chat)
    g.add_node("synthesize", synthesize)

    g.add_edge(START, "router")
    g.add_conditional_edges(
        "router",
        lambda s: {"maths": "maths", "chat": "chat"}.get(s["route"], "info"),
        {"maths": "maths", "info": "info", "chat": "chat"},
    )
    g.add_conditional_edges(
        "info",
        lambda s: "maths" if s["route"] == "both" else "synthesize",
        {"maths": "maths", "synthesize": "synthesize"},
    )
    g.add_edge("maths", "synthesize")
    g.add_edge("synthesize", END)
    g.add_edge("chat", END)
    return g.compile()
