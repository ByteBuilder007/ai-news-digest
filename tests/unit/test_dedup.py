import pytest

from backend.dedup.text import TextDedup


class TestTextDedup:
    def test_exact_match(self):
        dedup = TextDedup()
        assert dedup.is_duplicate("OpenAI releases GPT-5", "OpenAI releases GPT-5")

    def test_different_titles(self):
        dedup = TextDedup()
        assert not dedup.is_duplicate(
            "Apple announces new iPhone",
            "Tesla reports record earnings",
        )

    def test_similar_titles_jaccard(self):
        dedup = TextDedup()
        # Higher word overlap should trigger Jaccard
        assert dedup.is_duplicate(
            "OpenAI releases GPT-5 with major improvements today",
            "OpenAI releases GPT-5 with major improvements now",
        )

    def test_find_duplicates(self):
        dedup = TextDedup()
        titles = [
            "OpenAI releases GPT-5 with major improvements",
            "OpenAI releases GPT-5 with major improvements now",
            "Apple announces iPhone 16",
            "OpenAI releases GPT-5 with major improvements today",
            "Tesla stock rises",
        ]
        groups = dedup.find_duplicates(titles)
        # Indices 0, 1, 3 should be grouped (all about "OpenAI releases GPT-5")
        assert len(groups) == 1
        assert sorted(groups[0]) == [0, 1, 3]


class TestSemanticDedup:
    @pytest.fixture(autouse=True)
    def skip_if_no_model(self):
        try:
            import sentence_transformers  # noqa: F401
        except ImportError:
            pytest.skip("sentence-transformers not installed")

    def test_encode(self):
        from backend.dedup.semantic import SemanticDedup

        dedup = SemanticDedup()
        embedding = dedup.encode("OpenAI releases GPT-5")
        assert len(embedding) == 384

    def test_cosine_similarity_identical(self):
        from backend.dedup.semantic import SemanticDedup

        dedup = SemanticDedup()
        emb = dedup.encode("OpenAI releases GPT-5")
        sim = dedup.cosine_similarity(emb, emb)
        assert sim == pytest.approx(1.0, abs=0.001)
