# ADR 0001: Access Labels Use Alternative-Tag Semantics

## Status

Accepted 2026-12-26.

## Context

`AccessContext.can_access()` and `ScopePolicy.allows()` had inconsistent label semantics:
intersection versus subset. Callers and the storage implementation could therefore observe different
authorization behavior.

## Decision

Use alternative-tag (OR) semantics for the current label model:

- tenant must match;
- a record must have at least one label;
- at least one record label must be in the caller's allowed labels.

AND semantics, compartments, inheritance, exceptions, and policy expressions are separate future
features. They must be explicit and cannot be silently inferred from sets.

## Consequences

This reconciles current APIs and fail-closes records with no labels. It does not establish production
authentication or a complete policy engine.
