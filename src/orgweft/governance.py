"""Tenant and access-label policy helpers for OrgWeft applications."""

from __future__ import annotations

from collections.abc import Iterable

from orgweft.models import AccessContext, AccessLabelMatchMode


class ScopePolicy:
    """Apply deterministic tenant and label scope checks."""

    def __init__(
        self,
        *,
        tenant_id: str,
        allowed_labels: Iterable[str],
        match_mode: AccessLabelMatchMode = AccessLabelMatchMode.ALL_OF,
    ) -> None:
        self.match_mode = AccessLabelMatchMode(match_mode)
        self.access = AccessContext(
            tenant_id=tenant_id,
            allowed_labels=set(allowed_labels),
        )

    def allows(self, *, tenant_id: str, access_labels: Iterable[str]) -> bool:
        return self.access.can_access(
            tenant_id,
            set(access_labels),
            match_mode=self.match_mode,
        )
