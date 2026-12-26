"""Tenant and access-label policy helpers for OrgWeft applications."""

from __future__ import annotations

from collections.abc import Iterable

from orgweft.models import AccessContext


class ScopePolicy:
    """Apply deterministic tenant and label scope checks."""

    def __init__(self, *, tenant_id: str, allowed_labels: Iterable[str]) -> None:
        self.access = AccessContext(
            tenant_id=tenant_id,
            allowed_labels=set(allowed_labels),
        )

    def allows(self, *, tenant_id: str, access_labels: Iterable[str]) -> bool:
        if tenant_id != self.access.tenant_id:
            return False
        return set(access_labels).issubset(self.access.allowed_labels)
