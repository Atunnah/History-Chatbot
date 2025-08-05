from __future__ import annotations

from dotenv import find_dotenv
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

from .models import AZUREOPENAIAPISettings
from .models import ChunkerSettings
from .models import ConverterSettings
from .models import MinIOSettings
from .models import OPENAIAPISettings
from .models import PostgresSettings
from .models import QdrantSettings
from .models import OllamaSettings

load_dotenv(find_dotenv('.env'), override=True)


class Settings(BaseSettings):

    openai: OPENAIAPISettings
    azureopenai: AZUREOPENAIAPISettings
    qdrant: QdrantSettings
    postgres: PostgresSettings
    minio: MinIOSettings
    converter: ConverterSettings
    chunker: ChunkerSettings
    ollama: OllamaSettings

    class Config:
        env_nested_delimiter = '__'
