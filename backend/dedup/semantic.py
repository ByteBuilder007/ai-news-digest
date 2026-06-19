import numpy as np

from backend.core.logging import get_logger

logger = get_logger(__name__)


class SemanticDedup:
    """Semantic deduplication using text embeddings."""

    COSINE_THRESHOLD = 0.88

    def __init__(self):
        self._model = None
        self._embedding_cache: dict[str, list[float]] = {}

    @property
    def model(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer

                self._model = SentenceTransformer("all-MiniLM-L6-v2")
                logger.info("embedding_model_loaded")
            except Exception as e:
                logger.error("embedding_model_load_failed", error=str(e))
                raise
        return self._model

    def encode(self, text: str) -> list[float]:
        """Encode text to embedding vector."""
        if not text:
            return []

        cache_key = text[:200]  # Cache by first 200 chars
        if cache_key in self._embedding_cache:
            return self._embedding_cache[cache_key]

        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            result = embedding.tolist()
            self._embedding_cache[cache_key] = result
            return result
        except Exception as e:
            logger.warning("embedding_failed", error=str(e))
            return None

    def cosine_similarity(self, emb1: list[float], emb2: list[float]) -> float:
        """Calculate cosine similarity between two embeddings."""
        if emb1 is None or emb2 is None or len(emb1) == 0 or len(emb2) == 0:
            return 0.0

        v1 = np.array(emb1)
        v2 = np.array(emb2)

        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(np.dot(v1, v2) / (norm1 * norm2))

    def is_duplicate(self, text1: str, text2: str) -> bool:
        """Check if two texts are semantically duplicate."""
        emb1 = self.encode(text1)
        emb2 = self.encode(text2)

        if emb1 is None or emb2 is None or len(emb1) == 0 or len(emb2) == 0:
            return False

        similarity = self.cosine_similarity(emb1, emb2)
        return similarity >= self.COSINE_THRESHOLD

    def find_duplicates(self, texts: list[str]) -> list[list[int]]:
        """Find groups of semantically duplicate texts."""
        n = len(texts)
        embeddings = [self.encode(t) for t in texts]
        return self._find_groups_from_embeddings(embeddings, n)

    def find_duplicates_by_embeddings(self, embeddings: list[list[float]]) -> list[list[int]]:
        """Find duplicate groups using pre-computed embeddings."""
        n = len(embeddings)
        return self._find_groups_from_embeddings(embeddings, n)

    def _find_groups_from_embeddings(
        self, embeddings: list[list[float]], n: int
    ) -> list[list[int]]:
        visited = [False] * n
        groups: list[list[int]] = []

        for i in range(n):
            if visited[i] or not embeddings[i]:
                continue

            group = [i]
            visited[i] = True

            for j in range(i + 1, n):
                if visited[j] or not embeddings[j]:
                    continue

                sim = self.cosine_similarity(embeddings[i], embeddings[j])
                if sim >= self.COSINE_THRESHOLD:
                    group.append(j)
                    visited[j] = True

            if len(group) > 1:
                groups.append(group)

        return groups
