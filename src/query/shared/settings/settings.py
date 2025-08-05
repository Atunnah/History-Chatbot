from __future__ import annotations

from dotenv import find_dotenv
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

from .models import OPENAIAPISettings
from .models import PostgresSettings
from .models import QdrantSettings
from .models import OllamaSettings
from .models import GroqSettings

load_dotenv(find_dotenv('.env'), override=True)


class Settings(BaseSettings):

    openai: OPENAIAPISettings
    qdrant: QdrantSettings
    postgres: PostgresSettings
    ollama: OllamaSettings
    groq: GroqSettings

    class Config:
        env_nested_delimiter = '__'
