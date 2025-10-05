from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "ai-orchestrator"
    app_env: str = "dev"
    app_port: int = 8000
    # ...
    rag_min_confidence: float = 0.6
    rag_min_citations: int = 1
    # ...

    intent_high_threshold: float = 0.80
    intent_low_threshold: float = 0.55
    default_language: str = "en"

    # Ticket Agent bridge
    ticket_agent_mode: str = "dry_run"  # "dry_run" | "http"
    ticket_agent_base_url: str | None = None  # e.g., https://agent.example.com
    ticket_agent_token: str | None = None  # Bearer token if needed

    enable_llm: bool = False
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_api_key: str | None = None

    class Config:
        env_file = ".env"

settings = Settings()
