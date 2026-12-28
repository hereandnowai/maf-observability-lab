"""Builds the one agent that all seven observability labs share."""

from agent_framework import Agent, AgentSession

from provider import get_chat_client
from tools import calculate_premium, search_policy_docs

INSTRUCTIONS = (
    "You are a friendly health insurance helper. "
    "Use search_policy_docs for questions about rules, waiting periods, claims or renewals. "
    "Use calculate_premium when the user asks what a policy would cost. "
    "Answer in two or three short sentences and never invent policy rules."
)

agent: Agent = get_chat_client().as_agent(  # as_agent wraps a chat client into a running agent
    name="PolicyHelper",
    instructions=INSTRUCTIONS,
    tools=[search_policy_docs, calculate_premium],  # two tools, so the trace shows a real choice
)

# Conversations live in this dictionary, so they vanish when the server restarts.
# That is fine for a lab. In production use a database or a cache such as Redis.
SESSIONS: dict[str, AgentSession] = {}


def get_session(session_id: str) -> AgentSession:
    """Return the saved conversation for this browser tab, creating it on first use."""
    if session_id not in SESSIONS:
        SESSIONS[session_id] = agent.create_session()
    return SESSIONS[session_id]


async def ask(session_id: str, message: str) -> str:
    """Send one user message to the agent and return its reply as plain text."""
    response = await agent.run(message, session=get_session(session_id))
    return response.text or "The model returned an empty answer. Try asking again."
