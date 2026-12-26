"""Small provider-independent lexical retrieval helpers."""

from __future__ import annotations

from collections.abc import Iterable


def lexical_score(query: str, text: str) -> float:
    """Return the fraction of distinct multi-character query terms found in text."""
    query_terms = {term.casefold() for term in query.split() if len(term) > 1}
    if not query_terms:
        return 0.0
    text_terms = set(text.casefold().split())
    return len(query_terms.intersection(text_terms)) / len(query_terms)


def rank_texts(query: str, texts: Iterable[str]) -> list[tuple[int, str, float]]:
    """Rank (index, text, score) tuples deterministically by descending score."""
    ranked = [
        (index, text, lexical_score(query, text))
        for index, text in enumerate(texts)
    ]
    return sorted(ranked, key=lambda item: (-item[2], item[0]))
