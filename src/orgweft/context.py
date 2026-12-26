"""Permission-aware retrieval and bounded context compilation."""

from __future__ import annotations

from orgweft.models import AccessContext, ContextBundle, ContextItem
from orgweft.protocols import KnowledgeStore


def _estimate_tokens(text: str) -> int:
    # Conservative approximation for mixed prose/code; not a tokenizer guarantee.
    return max(1, (len(text) + 3) // 4)


class ContextCompiler:
    def __init__(self, store: KnowledgeStore) -> None:
        self.store = store

    def compile(
        self,
        query: str,
        *,
        access: AccessContext,
        token_budget: int = 2000,
        max_items: int = 30,
        valid_at=None,
        recorded_before=None,
    ) -> ContextBundle:
        if token_budget < 1:
            raise ValueError("token_budget must be positive")
        if max_items < 1:
            raise ValueError("max_items must be positive")
        events = self.store.search_events(query, access, limit=max_items * 5)
        assertions = self.store.search_assertions(
            query, access, limit=max_items * 5, valid_at=valid_at,
            recorded_before=recorded_before,
        )
        candidates: list[tuple[float, ContextItem]] = []
        query_terms = {t.casefold() for t in query.split() if len(t) > 1}
        for event in events:
            text_terms = set(event.content.casefold().split())
            score = len(query_terms.intersection(text_terms)) / max(1, len(query_terms))
            item = ContextItem(
                item_id=event.event_id,
                item_type="event",
                text=event.content,
                score=score,
                source_ids=[event.source_id],
                recorded_at=event.recorded_at,
                metadata={"event_type": event.event_type, "actor": event.actor},
            )
            candidates.append((score, item))
        evidence_map = {}
        for assertion in assertions:
            evidence = self.store.get_evidence_for_assertion(assertion, access)
            for record in evidence:
                evidence_map[record.evidence_id] = record
            value = assertion.object_value if assertion.object_value is not None else assertion.object_entity_id
            text = f"{assertion.subject_id} --{assertion.predicate}--> {value}"
            score = sum(1 for term in query_terms if term in text.casefold()) / max(1, len(query_terms))
            item = ContextItem(
                item_id=assertion.assertion_id,
                item_type="assertion",
                text=text,
                score=score + assertion.confidence * 0.1,
                evidence_ids=assertion.evidence_ids,
                source_ids=sorted({e.source_id for e in evidence}),
                recorded_at=assertion.recorded_at,
                valid_from=assertion.valid_from,
                valid_to=assertion.valid_to,
                metadata={"confidence": assertion.confidence, "status": assertion.status},
            )
            candidates.append((item.score, item))
        candidates.sort(key=lambda pair: (-pair[0], pair[1].item_type, pair[1].item_id))
        selected: list[ContextItem] = []
        used = 0
        truncated = False
        for _, item in candidates:
            if len(selected) >= max_items:
                truncated = True
                break
            cost = _estimate_tokens(item.text)
            if used + cost > token_budget:
                truncated = True
                continue
            selected.append(item)
            used += cost
        selected_evidence_ids = {eid for item in selected for eid in item.evidence_ids}
        return ContextBundle(
            query=query,
            tenant_id=access.tenant_id,
            items=selected,
            evidence=[evidence_map[eid] for eid in sorted(selected_evidence_ids) if eid in evidence_map],
            estimated_tokens=used,
            truncated=truncated,
            limitations=[
                "Starter retrieval uses lexical matching, not embedding or learned reranking.",
                "The token estimate is approximate and is not tied to a model tokenizer.",
            ],
        )
