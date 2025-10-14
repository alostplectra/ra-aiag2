import os
from dataclasses import dataclass


@dataclass
class OracleConfig:
    user: str
    password: str
    dsn: str
    encoding: str = "UTF-8"
    nencoding: str = "UTF-8"
    table_name: str = "AI_KNOWLEDGE"
    content_column: str = "CONTENT"
    title_column: str | None = None


@dataclass
class ModelConfig:
    base_url: str
    model: str = "GPT-OSS:20b"
    temperature: float = 0.0
    max_tokens: int = 512
    api_key: str | None = None
    auth_header: str = "Authorization"
    auth_scheme: str = "Bearer"


@dataclass
class AppConfig:
    oracle: OracleConfig
    model: ModelConfig
    max_rows: int = 20
    similarity_threshold: float = 0.1
    api_host: str = "0.0.0.0"
    api_port: int = 9015


def load_config() -> AppConfig:
    """Load configuration from environment variables."""
    oracle = OracleConfig(
        user=os.getenv("ORACLE_USER", ""),
        password=os.getenv("ORACLE_PASSWORD", ""),
        dsn=os.getenv("ORACLE_DSN", ""),
        encoding=os.getenv("ORACLE_ENCODING", "UTF-8"),
        nencoding=os.getenv("ORACLE_NENCODING", "UTF-8"),
        table_name=os.getenv("ORACLE_TABLE", "AI_KNOWLEDGE"),
        content_column=os.getenv("ORACLE_CONTENT_COLUMN", "CONTENT"),
        title_column=os.getenv("ORACLE_TITLE_COLUMN"),
    )
    model = ModelConfig(
        base_url=os.getenv("MODEL_BASE_URL", "http://172.19.242.56:5050/v1"),
        model=os.getenv("MODEL_NAME", "GPT-OSS:20b"),
        temperature=float(os.getenv("MODEL_TEMPERATURE", "0.0")),
        max_tokens=int(os.getenv("MODEL_MAX_TOKENS", "512")),
        api_key=os.getenv("MODEL_API_KEY"),
        auth_header=os.getenv("MODEL_AUTH_HEADER", "Authorization"),
        auth_scheme=os.getenv("MODEL_AUTH_SCHEME", "Bearer"),
    )
    max_rows = int(os.getenv("ORACLE_MAX_ROWS", "20"))
    similarity_threshold = float(os.getenv("SIMILARITY_THRESHOLD", "0.1"))
    api_host = os.getenv("APP_HOST", "0.0.0.0")
    api_port = int(os.getenv("APP_PORT", "9015"))
    return AppConfig(
        oracle=oracle,
        model=model,
        max_rows=max_rows,
        similarity_threshold=similarity_threshold,
        api_host=api_host,
        api_port=api_port,
    )
