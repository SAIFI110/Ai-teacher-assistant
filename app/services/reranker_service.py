from sentence_transformers import CrossEncoder

from app.config import Settings


class RerankerService:

    def __init__(self):

        self.model_name = getattr(
            Settings,
            "RERANKER_MODEL",
            "cross-encoder/ms-marco-MiniLM-L6-v2",
        )

        self.model = CrossEncoder(
            self.model_name,
            max_length=512,
        )

    def rerank(
        self,
        query: str,
        documents: list,
        top_k: int = 5,
    ) -> list[dict]:

        if not query.strip() or not documents:
            return []

        pairs = [
            (
                query,
                document.page_content,
            )
            for document in documents
        ]

        scores = self.model.predict(
            pairs,
            show_progress_bar=False,
        )

        ranked = []

        for document, score in zip(
            documents,
            scores,
        ):
            ranked.append(
                {
                    "document": document,
                    "score": float(score),
                }
            )

        ranked.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        return ranked[:top_k]


reranker_service = RerankerService()