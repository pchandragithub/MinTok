# ADR 0001: Phase-Wise LLD

Status: Accepted

## Context

MinTok has many future capabilities, including proxying, observability, auth, budgets, fallback, routing, caching, compression, collaboration, and enterprise controls.

## Decision

Create Low-Level Design documents phase by phase instead of creating one full end-to-end LLD at the beginning.

## Consequences

- Each phase stays focused.
- Later designs can use lessons from earlier implementation.
- Risky features do not pollute the initial transparent proxy implementation.

