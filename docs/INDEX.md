# Documentation index

This directory is the documentation home. The repository root contains the project README, changelog and security policy. AI coding-agent instructions are kept here in `CLAUDE.md`.

## Documentation tree

```text
docs/
├── CLAUDE.md
├── INDEX.md
├── project/
│   ├── ARCHITECTURE.md
│   └── DECISIONS.md
├── development/
│   ├── PROJECT_STRUCTURE.md
│   ├── BROWSER_TESTING.md
│   ├── ANDROID_VALIDATION.md
│   └── PERFORMANCE_AUDIT.md
├── features/
│   ├── CATALOG.md
│   └── CONSULTATIONS.md
├── planning/
│   └── ROADMAP.md
└── requirements/
    ├── ROUND_1.md
    └── CLIENT_INPUTS.md
```

Repository-root documents:

- [`../README.md`](../README.md) — project introduction, setup and local development.
- [`../CHANGELOG.md`](../CHANGELOG.md) — delivery history. `Unreleased` means changes not yet included in a merged delivery to `main`.
- [`../SECURITY.md`](../SECURITY.md) — supported versions and vulnerability reporting.

## Which document is authoritative?

| Topic | Source of truth |
|---|---|
| AI-agent working rules and approval workflow | [`CLAUDE.md`](CLAUDE.md) |
| System architecture and app responsibilities | [`project/ARCHITECTURE.md`](project/ARCHITECTURE.md) |
| D-number decisions, rationale and status | [`project/DECISIONS.md`](project/DECISIONS.md) |
| Physical codebase and file locations | [`development/PROJECT_STRUCTURE.md`](development/PROJECT_STRUCTURE.md) |
| Browser-test isolation, setup, execution and cleanup | [`development/BROWSER_TESTING.md`](development/BROWSER_TESTING.md) |
| Mobile performance audit methodology, metrics and evidence | [`development/PERFORMANCE_AUDIT.md`](development/PERFORMANCE_AUDIT.md) |
| Local private-LAN Android validation setup, workload, evidence and cleanup | [`development/ANDROID_VALIDATION.md`](development/ANDROID_VALIDATION.md) |
| Product fields, dates, image processing, gallery and product-page UX | [`features/CATALOG.md`](features/CATALOG.md) |
| Consultation forms, product-aware questions and notifications | [`features/CONSULTATIONS.md`](features/CONSULTATIONS.md) |
| Current phase/task status and next steps | [`planning/ROADMAP.md`](planning/ROADMAP.md) |
| Original matched questions and answers from Round 1 | [`requirements/ROUND_1.md`](requirements/ROUND_1.md) |
| Original client answers captured in Round 3 | [`requirements/CLIENT_INPUTS.md`](requirements/CLIENT_INPUTS.md) |

## Suggested reading paths

**Before any coding task:** read `CLAUDE.md`, then inspect the repository and the relevant feature document. Read Architecture when a change crosses application boundaries; read Decisions when it changes an agreed behavior.

**Catalog/product work:** `CLAUDE.md` → `features/CATALOG.md` → relevant decisions in `project/DECISIONS.md` → code and tests.

**Consultation work:** `CLAUDE.md` → `features/CONSULTATIONS.md` → `project/ARCHITECTURE.md` → code and tests.

**Browser testing:** `development/BROWSER_TESTING.md` for the dedicated E2E database, test fixtures, browser installation and local runs.

**Performance auditing:** `development/PERFORMANCE_AUDIT.md` for simulated mobile profiles, audited routes, recorded metrics and real-device validation limits. Use `development/ANDROID_VALIDATION.md` for the guarded local Android session and its physical-device workload.

**Planning work:** `planning/ROADMAP.md` for current status; `CHANGELOG.md` for history; `requirements/ROUND_1.md` for the original matched Q&A and `requirements/CLIENT_INPUTS.md` for Round 3 client input.

## Documentation rules

1. Each topic has one authoritative document. Other documents link to it instead of copying its detailed content.
2. `CLAUDE.md` contains working rules and navigation, not the complete project state or implementation details.
3. `ROADMAP.md` owns current progress. `CHANGELOG.md` owns the historical delivery record.
4. `DECISIONS.md` preserves decision history. A later choice amends or supersedes an earlier decision; it does not erase it.
5. Distinguish implemented on a branch, merged into `main`, and manually accepted. Never infer one from another.
6. Update relative links whenever a document moves.

## Requirements source note

ROUND_1.md is the original Round 1 matched questions-and-answers document, restored byte-for-byte from Git commit b65df6c. CLIENT_INPUTS.md preserves the Round 3 client input. The Round 2 update and follow-up question files remain separate source material and are not reproduced in this documentation tree.
