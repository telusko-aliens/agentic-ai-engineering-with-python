import os

from dotenv import load_dotenv

# Load environment variables from .env

load_dotenv()


# =========================================
# DATABASE CONFIGURATION
# =========================================

DATABASE_URL = os.environ["DATABASE_URL"]


# =========================================
# OPENAI CONFIGURATION
# =========================================

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

OPENAI_MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-4o-mini"
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "text-embedding-3-small"
)

EMBEDDING_DIMENSION = 1536


# =========================================
# FRONTEND CONFIGURATION
# =========================================

FRONTEND_URL = os.getenv(
    "FRONTEND_URL",
    "http://localhost:5173"
)