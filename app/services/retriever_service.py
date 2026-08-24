import json
from pathlib import Path

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore

from app.config import Settings
from app.database.qdrant import get_qdrant_client
from app.services.reranker_service import reranker_service


class RetrieverService:

    def __init__(self):

        # ============================================================
        # QDRANT
        # ============================================================

        self.client = get_qdrant_client()

        # ============================================================
        # EMBEDDINGS
        # ============================================================

        self.embeddings = OpenAIEmbeddings(
            model=Settings.EMBEDDING_MODEL
        )

        # ============================================================
        # VECTOR STORE
        # ============================================================

        self._initialize_vectorstore()

        self.vectorstore = QdrantVectorStore(
            client=self.client,
            collection_name=Settings.COLLECTION_NAME,
            embedding=self.embeddings,
        )

    # ================================================================
    # INITIALIZE VECTOR STORE
    # ================================================================

    def _initialize_vectorstore(self):

        collections = (
            self.client
            .get_collections()
            .collections
        )

        collection_names = [
            collection.name
            for collection in collections
        ]

        if Settings.COLLECTION_NAME in collection_names:

            print(
                f"Collection "
                f"'{Settings.COLLECTION_NAME}' "
                f"already exists."
            )

            return

        print(
            "Creating Qdrant collection..."
        )

        chunks_path = Path(
            Settings.CHUNKS_PATH
        )

        if not chunks_path.exists():

            raise FileNotFoundError(
                f"Chunks file not found: "
                f"{chunks_path}"
            )

        with open(
            chunks_path,
            "r",
            encoding="utf-8",
        ) as file:

            chunks = json.load(file)

        documents = []

        for chunk in chunks:

            document = Document(

                page_content=chunk["content"],

                metadata={

                    "chunk_id": chunk["chunkId"],

                    "page_start": (
                        chunk["pageSpan"]
                        ["pageStart"]
                    ),

                    "page_end": (
                        chunk["pageSpan"]
                        ["pageEnd"]
                    ),

                    "headers": chunk.get(
                        "pageHeaders",
                        [],
                    ),

                    "footers": chunk.get(
                        "pageFooters",
                        [],
                    ),

                    "domain": chunk.get(
                        "domain"
                    ),

                    "subdomain": chunk.get(
                        "subdomain"
                    ),

                    "learning_outcomes": (
                        chunk.get(
                            "learning_outcomes"
                        )
                    ),
                },
            )

            documents.append(
                document
            )

        QdrantVectorStore.from_documents(

            documents=documents,

            embedding=self.embeddings,

            url=Settings.QDRANT_URL,

            collection_name=(
                Settings.COLLECTION_NAME
            ),
        )

        print(
            f"Inserted {len(documents)} "
            f"chunks into Qdrant."
        )

    # ================================================================
    # RETRIEVAL
    # ================================================================

    def retrieve(
        self,
        query: str,
        k: int = 5,
        candidate_k: int = 15,
        fetch_k: int = 30,
        lambda_mult: float = 0.7,
    ):

        if not query.strip():
            return []

        # ============================================================
        # STAGE 1: MMR CANDIDATE RETRIEVAL
        # ============================================================

        candidates = (
            self.vectorstore
            .max_marginal_relevance_search(
                query=query,
                k=candidate_k,
                fetch_k=fetch_k,
                lambda_mult=lambda_mult,
            )
        )

        if not candidates:
            return []

        print(
            f"MMR returned "
            f"{len(candidates)} candidates."
        )

        # ============================================================
        # DEBUG: INSPECT MMR CANDIDATES
        # ============================================================

        print(
            "\n=== MMR CANDIDATES ==="
        )

        for i, document in enumerate(
            candidates
        ):

            metadata = (
                document.metadata or {}
            )

            print(
                f"\nMMR Candidate {i + 1}"
            )

            print(
                "Chunk ID:",
                metadata.get(
                    "chunk_id"
                )
            )

            print(
                "Page:",
                metadata.get(
                    "page_start"
                )
            )

            print(
                "Domain:",
                metadata.get(
                    "domain"
                )
            )

            print(
                "Subdomain:",
                metadata.get(
                    "subdomain"
                )
            )

            print(
                "Learning Outcomes:",
                metadata.get(
                    "learning_outcomes"
                )
            )

            print(
                "Content:",
                document.page_content[:300]
            )

        print(
            "\n========================\n"
        )

        # ============================================================
        # STAGE 2: REMOVE DUPLICATE CHUNKS
        # ============================================================

        unique_documents = []

        seen_chunk_ids = set()

        for document in candidates:

            metadata = (
                document.metadata or {}
            )

            chunk_id = metadata.get(
                "chunk_id"
            )

            if chunk_id:

                if chunk_id in seen_chunk_ids:
                    continue

                seen_chunk_ids.add(
                    chunk_id
                )

            unique_documents.append(
                document
            )

        # ============================================================
        # STAGE 3: CROSS-ENCODER RERANKING
        # ============================================================

        reranked = (
            reranker_service.rerank(
                query=query,
                documents=unique_documents,
                top_k=k,
            )
        )

        # ============================================================
        # STAGE 4: FINAL RESULT FORMAT
        # ============================================================

        results = []

        for item in reranked:

            document = item[
                "document"
            ]

            score = item[
                "score"
            ]

            results.append(
                (
                    document,
                    score,
                )
            )

        return results


# ====================================================================
# SINGLE RETRIEVER SERVICE INSTANCE
# ====================================================================

retriever_service = RetrieverService()