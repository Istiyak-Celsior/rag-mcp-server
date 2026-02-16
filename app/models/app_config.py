from pydantic import BaseModel
from pydantic_settings import BaseSettings
import yaml


class ServerConfig(BaseModel):
    embedding_folder: str
    data: str
    chunk_size: int
    overlap: int


class DatabaseConfig(BaseModel):
    url: str
    name: str


class LLMConfig(BaseModel):
    provider: str
    model: str
    temperature: float


class AppConfig(BaseSettings):
    server: ServerConfig
    database: DatabaseConfig
    llm: LLMConfig

    @classmethod
    def from_yaml(cls, path: str):
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        return cls(**data)
