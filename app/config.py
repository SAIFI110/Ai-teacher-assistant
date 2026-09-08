import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings:

    # Base Directories
   

    BASE_DIR = Path(__file__).resolve().parent.parent

    DATA_DIR = BASE_DIR / "data"
    DATABASE_DIR = BASE_DIR / "database"

    # Automatically create required folders
    DATA_DIR.mkdir(exist_ok=True)
    DATABASE_DIR.mkdir(exist_ok=True)

   
    # File Paths
   

    CHUNKS_PATH = DATA_DIR / "chunks.json"

    CHECKPOINT_PATH = DATABASE_DIR / "checkpoint.db"

   
    # OpenAI Configuration
   

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

    LLM_MODEL = os.getenv(
        "LLM_MODEL",
        "gpt-4.1-mini",
    )

    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        "text-embedding-3-small",
    )

    TEMPERATURE = float(
        os.getenv(
            "TEMPERATURE",
            0.0,
        )
    )

    # Qdrant Configuration
   

    QDRANT_URL = os.getenv(
        "QDRANT_URL"

    )
    QDRANT_API_KEY =os.getenv(
        "Qdrant_API_KEY",

    )

    COLLECTION_NAME = os.getenv(
        "COLLECTION_NAME",
        "assessment_collection",
    )

   
    # Retrieval Configuration
  

    TOP_K = int(
        os.getenv(
            "TOP_K",
            10,
        )
    )

    RERANKER_MODEL = (
    "cross-encoder/ms-marco-MiniLM-L6-v2"
)

   
    # Validation
  

    @classmethod
    def validate(cls):

        required = {
            "OPENAI_API_KEY": cls.OPENAI_API_KEY,
            "QDRANT_URL": cls.QDRANT_URL,
            "COLLECTION_NAME": cls.COLLECTION_NAME,
        }

        missing = [
            key
            for key, value in required.items()
            if not value
        ]

        if missing:
            raise ValueError(
                f"Missing environment variables: {', '.join(missing)}"
            )


settings = Settings()

settings.validate()