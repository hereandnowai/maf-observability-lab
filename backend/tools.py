"""The two tools the agent can pick between. Watching it choose is the point of the lab."""

from typing import Annotated

from pydantic import Field  # Agent Framework reads these descriptions to build the tool schema

POLICY_DOCS: dict[str, str] = {  # canned answers, so the lab works with no internet
    "waiting period": "Most illnesses have a 30 day waiting period. Pre-existing conditions wait 36 months.",
    "claim": "Claims must be filed within 15 days of discharge. Upload the bill, the discharge summary and an ID.",
    "cashless": "Cashless treatment works only at network hospitals. Ask for pre-authorisation 48 hours ahead.",
    "renewal": "Renew within 30 days of expiry to keep your waiting periods. After that the policy restarts.",
}


def search_policy_docs(
    topic: Annotated[str, Field(description="Policy topic, such as waiting period, claim, cashless or renewal")],
) -> str:
    """Look up one health insurance policy topic in the offline handbook."""
    question = topic.lower().strip()
    for name, answer in POLICY_DOCS.items():
        if name in question or question in name:  # loose match, so close wording still finds the note
            return answer
    return "No note found. Known topics are: waiting period, claim, cashless, renewal."


def calculate_premium(
    age: Annotated[int, Field(description="Age of the person in whole years")],
    cover_lakhs: Annotated[int, Field(description="Cover amount wanted, in lakhs of rupees")],
) -> str:
    """Estimate the yearly premium in rupees for a given age and cover amount."""
    if age < 1 or age > 100:  # guard against nonsense the model may invent
        return "Age must be between 1 and 100."
    if cover_lakhs < 1 or cover_lakhs > 100:
        return "Cover must be between 1 and 100 lakhs."
    base = cover_lakhs * 1200  # 1200 rupees per lakh of cover
    loading = base * (age // 10) * 0.10  # each decade of age adds 10 percent
    total = round(base + loading)
    return f"Estimated yearly premium for age {age} with {cover_lakhs} lakh cover: {total} rupees."
