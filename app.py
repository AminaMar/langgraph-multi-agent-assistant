"""Run locally:  python app.py   (needs GROQ_API_KEY in your environment or in a .env file)."""
from dotenv import load_dotenv

load_dotenv()

from src.agents import build_agents  # noqa: E402
from src.config import get_llm  # noqa: E402
from src.graph import build_graph  # noqa: E402
from src.ui import build_ui  # noqa: E402

if __name__ == "__main__":
    llm = get_llm()
    agent_maths, agent_info = build_agents(llm)
    graph = build_graph(llm, agent_maths, agent_info)
    build_ui(graph).launch()
