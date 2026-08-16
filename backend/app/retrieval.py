import math
import re
from collections import Counter

from app.knowledge_base import ARTICLES, Article
from app.models import Citation

TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9-]{1,}")


def tokenize(text: str) -> list[str]:
    return [match.group(0).lower() for match in TOKEN_RE.finditer(text)]


class TfidfRetriever:
    def __init__(self, articles: list[Article] | None = None) -> None:
        self.articles = articles or ARTICLES
        self.documents = [tokenize(f"{article.title} {article.category} {article.body}") for article in self.articles]
        self.document_frequency = Counter(token for doc in self.documents for token in set(doc))

    def search(self, query: str, limit: int = 3) -> list[Citation]:
        query_terms = Counter(tokenize(query))
        if not query_terms:
            return []

        scored: list[tuple[float, Article]] = []
        for article, doc in zip(self.articles, self.documents):
            score = self._cosine(query_terms, Counter(doc))
            if score > 0:
                scored.append((score, article))

        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            Citation(
                article_id=article.article_id,
                title=article.title,
                snippet=article.body,
                score=round(score, 3),
            )
            for score, article in scored[:limit]
        ]

    def _idf(self, token: str) -> float:
        return math.log((len(self.documents) + 1) / (self.document_frequency[token] + 1)) + 1

    def _vector(self, counts: Counter[str]) -> dict[str, float]:
        return {token: count * self._idf(token) for token, count in counts.items()}

    def _cosine(self, left_counts: Counter[str], right_counts: Counter[str]) -> float:
        left = self._vector(left_counts)
        right = self._vector(right_counts)
        shared = set(left) & set(right)
        numerator = sum(left[token] * right[token] for token in shared)
        left_norm = math.sqrt(sum(value * value for value in left.values()))
        right_norm = math.sqrt(sum(value * value for value in right.values()))
        if left_norm == 0 or right_norm == 0:
            return 0.0
        return numerator / (left_norm * right_norm)
