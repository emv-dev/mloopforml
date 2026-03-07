# State: mloopforml

**Last updated:** 2026-03-06

---

## Project Reference

**Core value:** A researcher can `pip install mloopforml`, write a decorator with parameter ranges, and have a working hyperparameter optimization loop running in under 5 minutes — without learning a framework.

**Current focus:** Phase 1 — Scaffold & Packaging Pipeline

---

## Current Position

| Field | Value |
|-------|-------|
| Phase | 1 — Scaffold & Packaging Pipeline |
| Plan | None started |
| Status | Not started |
| Phase goal | A properly structured, publishable Python package exists on PyPI before any library code is written |

**Progress:**
```
Phase 1 [          ] 0%
Phase 2 [          ] 0%
Phase 3 [          ] 0%
Phase 4 [          ] 0%
────────────────────────
Overall [          ] 0%
```

---

## Performance Metrics

| Metric | Value |
|--------|-------|
| Phases total | 4 |
| Phases complete | 0 |
| Plans written | 0 |
| Plans complete | 0 |
| Requirements mapped | 26/26 |
| Requirements done | 0/26 |

---

## Accumulated Context

### Key Decisions

| Decision | Rationale |
|----------|-----------|
| 4 phases (coarse granularity) | Phase 4+5 merged — decorator is thin glue over optimizer |
| Packaging first | PyPI Trusted Publishing mistakes are irreversible; fix once at phase 1 |
| Neural net in isolation (Phase 3) | Most complex component; test with synthetic objectives before wiring into optimizer |
| numpy-only MLP, no ML runtime deps | Non-negotiable — adoption collapses with a 2GB transitive dep |
| `direction=` on decorator | Negating cost internally; users never flip their own score |

### Critical Pitfalls (from research)

1. **Surrogate cold start** — surrogate must not activate until bootstrap phase complete (`max(10, 2*n_params)` random trials first)
2. **Missing normalization** — inputs/outputs must be StandardScaler-normalized internally; unnormalized large-magnitude inputs cause NaN gradients
3. **Trusted Publishing vs API token** — use OIDC from day one; never commit `PYPI_API_TOKEN`
4. **`requires-python = ">=3.11"`** — not 3.9; numpy 2.x requires 3.11+

### Open Questions (deferred to Phase 3)

- MLP activation: ReLU vs GELU approximation
- Gradient strategy for scipy: analytical backprop vs finite differences
- Optimal `n_initial_random` default for typical 2–8 param, 20–100 iteration budgets

### Blockers

None.

### TODOs

- [ ] Start Phase 1: create repo structure, `pyproject.toml`, GitHub Actions workflows

---

## Session Continuity

To resume: read `.planning/ROADMAP.md` for phase structure, `.planning/REQUIREMENTS.md` for requirement IDs, this file for current position and decisions made.

Next action: `/gsd-plan-phase 1`

---
*State initialized: 2026-03-06 during roadmap creation*
