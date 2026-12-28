"""Picks the AI model provider from AI_PROVIDER and returns one chat client."""

from agent_framework.openai import OpenAIChatCompletionClient  # one class covers all four providers

from env import get, need

# Small local models often ignore tools, and some (gemma3:4b) refuse them outright.
# Known good here: qwen3:4b (small and quick) and nemotron-3.5-lightning (large and slower).
OPENAI_COMPATIBLE: dict[str, tuple[str, str]] = {  # provider -> (base URL, name of its key variable)
    "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY"),
    "ollama-local": (get("OLLAMA_BASE_URL", "http://127.0.0.1:11434/v1"), "OLLAMA_API_KEY"),  # see README on ports
    "ollama-cloud": ("https://ollama.com/v1", "OLLAMA_API_KEY"),
}


def get_chat_client() -> OpenAIChatCompletionClient:
    """Build the chat client for whichever provider AI_PROVIDER names."""
    provider = get("AI_PROVIDER", "ollama-local")  # default runs with no API key at all
    if provider == "foundry":  # the one provider that is not plain OpenAI-compatible
        model = need("AZURE_OPENAI_MODEL")  # in Azure this is your deployment name, not a model id
        print(f"[provider] foundry (Azure OpenAI), deployment: {model}")
        return OpenAIChatCompletionClient(
            model=model,
            api_key=need("AZURE_OPENAI_API_KEY"),
            azure_endpoint=need("AZURE_OPENAI_ENDPOINT"),  # passing this switches the client to Azure
            api_version=get("AZURE_OPENAI_API_VERSION", "2024-10-21"),
        )
    if provider not in OPENAI_COMPATIBLE:
        known = "foundry, " + ", ".join(OPENAI_COMPATIBLE)  # keeps this message honest if the table grows
        raise SystemExit(f"AI_PROVIDER '{provider}' is not known. Use one of: {known}.")
    base_url, key_variable = OPENAI_COMPATIBLE[provider]
    model = get("MODEL_NAME", "qwen3:4b")  # first run: ollama pull qwen3:4b
    key = get(key_variable) if provider == "ollama-local" else need(key_variable)
    print(f"[provider] {provider}, model: {model}")
    return OpenAIChatCompletionClient(
        model=model,
        api_key=key or "not-needed",  # a local Ollama server accepts any placeholder key
        base_url=base_url,
    )
