from langchain.agents import create_agent

from src.tools import INFO_TOOLS, MATHS_TOOLS


def build_agents(llm):
    """Create the two tool-using agents (LangChain agents run on LangGraph under the hood)."""
    agent_maths = create_agent(
        llm, MATHS_TOOLS,
        system_prompt=("You are a maths assistant. Always use your tools to compute. "
                       "Reply in the same language as the user."),
    )
    agent_info = create_agent(
        llm, INFO_TOOLS,
        system_prompt=("You are an information assistant. Use wikipedia for encyclopedic topics, "
                       "web_search for news and prices, weather and date_time for the rest. "
                       "Reply in the same language as the user."),
    )
    return agent_maths, agent_info
