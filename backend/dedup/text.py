import re

from textdistance import jaccard, levenshtein

from backend.core.logging import get_logger

logger = get_logger(__name__)


class TextDedup:
    """Text-based deduplication using title similarity."""

    # Thresholds for duplicate detection
    JACCARD_THRESHOLD = 0.7
    LEVENSHTEIN_THRESHOLD = 0.85

    def __init__(self):
        self._cache: dict[str, set[str]] = {}

    def is_duplicate(self, title1: str, title2: str) -> bool:
        """Check if two titles represent the same news event."""
        if not title1 or not title2:
            return False

        t1 = self._normalize(title1)
        t2 = self._normalize(title2)

        # Exact match
        if t1 == t2:
            return True

        # Jaccard similarity on words
        words1 = set(t1.split())
        words2 = set(t2.split())

        if not words1 or not words2:
            return False

        jaccard_sim = jaccard.similarity(words1, words2)
        if jaccard_sim >= self.JACCARD_THRESHOLD:
            return True

        # Levenshtein similarity on normalized text
        lev_sim = levenshtein.normalized_similarity(t1, t2)
        if lev_sim >= self.LEVENSHTEIN_THRESHOLD:
            return True

        return False

    def _normalize(self, text: str) -> str:
        """Normalize text for comparison."""
        # Lowercase
        text = text.lower()
        # Remove extra whitespace
        text = " ".join(text.split())
        # Remove common prefix words
        text = re.sub(r"^(breaking:|update:|exclusive:)\s*", "", text, flags=re.IGNORECASE)
        # Remove punctuation for core comparison
        text = re.sub(r"[^\w\s]", "", text)
        return text.strip()

    def find_duplicates(self, titles: list[str]) -> list[list[int]]:
        """Find groups of duplicate titles.

        Returns list of index groups where each group contains duplicate titles.
        """
        n = len(titles)
        visited = [False] * n
        groups: list[list[int]] = []

        for i in range(n):
            if visited[i]:
                continue

            group = [i]
            visited[i] = True

            for j in range(i + 1, n):
                if visited[j]:
                    continue
                if self.is_duplicate(titles[i], titles[j]):
                    group.append(j)
                    visited[j] = True

            if len(group) > 1:
                groups.append(group)

        return groups
