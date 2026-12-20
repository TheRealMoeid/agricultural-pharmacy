# CLAUDE.md

**Purpose:** working instructions for AI coding agents contributing to the agricultural pharmacy website. This is the entry point, not an encyclopedia. Use [`INDEX.md`](INDEX.md) to find the authoritative reference for a topic.

Last reviewed: 2026-12-20
Implementation baseline reviewed: `main` at `6c28b04`, after PR #24 merged on 2026-12-20. PRs #23 and #24 added isolated browser QA infrastructure and coverage without changing production behavior.

## Project in one minute

A Persian-language, RTL catalog and consultation website for a plant-protection pharmacy in Gonbad-e Kavus. Customers browse products and contact the store; ordering is by phone. There are no public prices, cart, online payments or customer accounts. Many visitors use phones on weak mobile connections, so pages and images must stay lightweight.

Main stack: Python 3.13 or newer, Django 5.2, PostgreSQL 17, server-rendered templates, Tailwind CSS and small amounts of vanilla JavaScript. The project is Persian-facing; customer-visible text is Persian. See [`project/ARCHITECTURE.md`](project/ARCHITECTURE.md).

## Non-negotiable product constraints

- Do not add product prices, cart, online checkout, customer accounts or per-batch inventory unless Moeid explicitly changes scope.
- Product stock is only **available / unavailable**. The store is contacted for price and ordering.
- Keep the site Persian and RTL. Use the existing self-hosted Vazirmatn fonts and avoid third-party scripts, fonts, image hosts or services.
- Optimize for low-bandwidth mobile visitors. Reuse the existing image pipeline; do not retain uploaded originals or bypass validation.
- Keep product-data and date behavior aligned with [`features/CATALOG.md`](features/CATALOG.md). Keep consultation behavior aligned with [`features/CONSULTATIONS.md`](features/CONSULTATIONS.md).
- Do not treat a feature-branch implementation as merged into `main` unless the merge is verified.

## Working agreement

1. **Inspect first.** Read this file and [`INDEX.md`](INDEX.md), then the relevant feature/architecture documents. Inspect the actual repository, current branch, working tree, and relevant tests before proposing code changes. Do not rely on an old summary when current files can be inspected.
2. **Diagnose before editing.** Explain the root cause, viable options, trade-offs/risks, fit with the existing architecture, and tests. Put the recommended approach first.
3. **Wait for approval.** Do not begin implementation until Moeid approves the proposed approach. Do not broaden the task or refactor unrelated code without approval.
4. **Respect branch boundaries.** Use a separate branch per task. Do not modify the user's active branch directly. Confirm the base branch and its state before preparing a change; never assume unmerged work is present in `main`.
5. **Deliver predictably.** Default to a `.patch` for code changes unless Moeid asks for another format. Include the suggested branch name, commit message, apply/check commands and relevant test commands. If a different delivery format is requested, use it.
6. **Validate.** Run the narrowest relevant tests, then broader checks when practical. Report exactly what was run and its result. Do not describe a test subset as the full suite.
7. **Update documentation.** Update the authoritative document(s) and changelog in the same task. Update [`development/PROJECT_STRUCTURE.md`](development/PROJECT_STRUCTURE.md) when paths or files are added, removed or moved. Keep current status in [`planning/ROADMAP.md`](planning/ROADMAP.md), not duplicated here.
8. **Be honest about access.** Do not claim to have edited local files, run local commands or inspected an unavailable checkout. Give commands for Moeid to run when direct access is unavailable.

## Approval and decision records

- Moeid is the final approver for product and architectural decisions.
- Give each new decision the next available D-number and record its rationale, alternatives and cost in [`project/DECISIONS.md`](project/DECISIONS.md).
- Do not silently rewrite history. Mark a decision as amended or superseded and link to the decision that replaces it.
- Keep `CONFIRMED`, `PLANNED` and `OPEN` states accurate. Implementation, acceptance and merge into `main` are different states; say which one is meant.

## Documentation map

- [`INDEX.md`](INDEX.md) — documentation tree and reading guide.
- [`project/ARCHITECTURE.md`](project/ARCHITECTURE.md) — system design and component responsibilities.
- [`project/DECISIONS.md`](project/DECISIONS.md) — D-number decision history and outstanding decisions.
- [`development/PROJECT_STRUCTURE.md`](development/PROJECT_STRUCTURE.md) — codebase/file map.
- [`development/BROWSER_TESTING.md`](development/BROWSER_TESTING.md) — isolated Playwright setup, local run instructions and cleanup.
- [`development/PERFORMANCE_AUDIT.md`](development/PERFORMANCE_AUDIT.md) — repeatable mobile/network-emulated performance measurements and their limits.
- [`features/CATALOG.md`](features/CATALOG.md) — product fields, dates, images, gallery and product-page UX.
- [`features/CONSULTATIONS.md`](features/CONSULTATIONS.md) — customer requests and notifications.
- [`planning/ROADMAP.md`](planning/ROADMAP.md) — phase/task progress, branch boundary and next steps.
- [`requirements/ROUND_1.md`](requirements/ROUND_1.md) — original Round 1 matched questions and answers.
- [`requirements/CLIENT_INPUTS.md`](requirements/CLIENT_INPUTS.md) — preserved Round 3 client responses; input evidence, not implementation status.

## Commands and validation baseline

Run commands from the repository root with the project's virtual environment active:

```powershell
pytest
python manage.py check
python manage.py makemigrations --check --dry-run
python scripts/tailwind.py build
```

The PR #19 application baseline was locally verified on 2026-12-18: `pytest` (**1,081 passed**), `pytest apps/catalog/tests/test_product_gallery.py -q` (**5 passed**), `manage.py check` (no issues), and `makemigrations --check --dry-run` (no changes detected). These results are local and do not imply a GitHub Actions run. See [`planning/ROADMAP.md`](planning/ROADMAP.md).
