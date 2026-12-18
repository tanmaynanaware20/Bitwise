import os
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from dotenv import load_dotenv

load_dotenv()


def build_sqlalchemy_url(raw_url: str) -> str:
    """Convert a PostgreSQL URL (including Prisma ?schema=public) to SQLAlchemy + psycopg format."""
    parsed = urlparse(raw_url.strip())
    scheme = "postgresql+psycopg" if parsed.scheme in ("postgresql", "postgres") else parsed.scheme
    filtered_query = [(k, v) for k, v in parse_qsl(parsed.query) if k.lower() != "schema"]
    return urlunparse(parsed._replace(scheme=scheme, query=urlencode(filtered_query)))


class Settings:
    PORT: int = int(os.getenv("PORT", "5000"))
    NODE_ENV: str = os.getenv("NODE_ENV", "development")
    RAW_DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:root@localhost:5432/bite?schema=public",
    )
    DATABASE_URL: str = build_sqlalchemy_url(RAW_DATABASE_URL)
    JWT_SECRET: str = os.getenv(
        "JWT_SECRET",
        "bitewise_jwt_secret_key_change_in_production_32chars",
    )
    CORS_ORIGIN: str = os.getenv("CORS_ORIGIN", "http://localhost:5173")
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "").strip().strip('"').strip("'")


settings = Settings()
