"""Conservative, evidence-first insight signals."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone

from orgweft.models import AccessContext, InsightRecord
from orgweft.protocols import KnowledgeStore


def _aware(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


class InsightEngine:
    """Detect simple repetition and overlapping-value conflicts.

    Findings are signals requiring review. This module makes no causal claims.
    """

    def __init__(self, store: KnowledgeStore) -> None:
        self.store = store

    def detect(self, access: AccessContext, *, min_sources: int = 2) -> list[InsightRecord]:
        assertions = self.store.list_assertions(access, include_non_active=False)
        groups: dict[tuple[str, str], list] = defaultdict(list)
        for assertion in assertions:
            groups[(assertion.subject_id, assertion.predicate)].append(assertion)
        findings: list[InsightRecord] = []
        for (subject, predicate), records in groups.items():
            by_value: dict[str, list] = defaultdict(list)
            for record in records:
                value = record.object_value if record.object_value is not None else record.object_entity_id or ""
                by_value[value].append(record)
            for value, repeated in by_value.items():
                source_ids = set()
                evidence_ids = set()
                for record in repeated:
                    for evidence in self.store.get_evidence_for_assertion(record, access):
                        source_ids.add(evidence.source_id)
                        evidence_ids.add(evidence.evidence_id)
                if len(source_ids) >= min_sources:
                    findings.append(InsightRecord(
                        tenant_id=access.tenant_id,
                        insight_type="repeated_assertion",
                        title=f"Repeated evidence for {subject} / {predicate}",
                        description=(f"The assertion '{subject} --{predicate}--> {value}' is supported "
                                     f"by {len(source_ids)} distinct sources. Repetition indicates corroboration "
                                     "candidates, not independent proof of truth."),
                        severity="info",
                        confidence=min(0.95, 0.5 + 0.1 * len(source_ids)),
                        assertion_ids=[r.assertion_id for r in repeated],
                        evidence_ids=sorted(evidence_ids),
                        metadata={"distinct_source_count": len(source_ids)},
                    ))
            values = list(by_value.items())
            for index, (value_a, records_a) in enumerate(values):
                for value_b, records_b in values[index + 1:]:
                    if value_a == value_b:
                        continue
                    if self._overlap(records_a, records_b):
                        findings.append(InsightRecord(
                            tenant_id=access.tenant_id,
                            insight_type="potential_conflict",
                            title=f"Potential conflicting values for {subject} / {predicate}",
                            description=(f"Active assertions contain different values ('{value_a}' and '{value_b}') "
                                         "for the same subject and predicate over overlapping or unknown time ranges. "
                                         "Review whether this is a conflict, a missing temporal qualifier, or a modeling issue."),
                            severity="warning",
                            confidence=0.7,
                            assertion_ids=[r.assertion_id for r in records_a + records_b],
                            evidence_ids=sorted({eid for r in records_a + records_b for eid in r.evidence_ids}),
                            metadata={"values": [value_a, value_b]},
                        ))
        return findings

    @staticmethod
    def _overlap(left: list, right: list) -> bool:
        # Unknown boundaries are conservatively considered overlapping.
        for a in left:
            for b in right:
                a_start = _aware(a.valid_from) if a.valid_from else datetime.min.replace(tzinfo=timezone.utc)
                a_end = _aware(a.valid_to) if a.valid_to else datetime.max.replace(tzinfo=timezone.utc)
                b_start = _aware(b.valid_from) if b.valid_from else datetime.min.replace(tzinfo=timezone.utc)
                b_end = _aware(b.valid_to) if b.valid_to else datetime.max.replace(tzinfo=timezone.utc)
                if max(a_start, b_start) <= min(a_end, b_end):
                    return True
        return False
