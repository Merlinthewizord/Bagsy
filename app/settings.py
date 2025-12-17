from pydantic import BaseModel
from dotenv import dotenv_values
import os

# Load from .env file first, then fallback to os.environ
_env_vals = dotenv_values(".env")

def _get_env(key: str, default: str = "") -> str:
    """Get environment variable from .env file first, then os.environ"""
    return _env_vals.get(key) or os.getenv(key, default)

class Settings(BaseModel):
    model_dir: str = _get_env("MODEL_DIR", r"models\tinyllama")
    max_new_tokens: int = int(_get_env("MAX_NEW_TOKENS", "1024"))
    temperature: float = float(_get_env("TEMPERATURE", "0.7"))
    top_p: float = float(_get_env("TOP_P", "0.95"))
    host: str = _get_env("HOST", "0.0.0.0")
    port: int = int(_get_env("PORT", "8000"))
    mem0_api_key: str = _get_env("MEM0_API_KEY", "")
    use_openai: bool = _get_env("USE_OPENAI", "false").lower() == "true"
    openai_api_key: str = _get_env("OPENAI_API_KEY", "")
    openai_model: str = _get_env("OPENAI_MODEL", "gpt-4o-mini")

settings = Settings()
