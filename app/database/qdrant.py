from qdrant_client import QdrantClient

from app.config import Settings



_qdrant_client: QdrantClient | None = None


def get_qdrant_client() -> QdrantClient:
  

    global _qdrant_client

    if _qdrant_client is None:

        _qdrant_client = QdrantClient(
        url=Settings.QDRANT_URL,
        api_key=Settings.QDRANT_API_KEY

            
        )

    return _qdrant_client