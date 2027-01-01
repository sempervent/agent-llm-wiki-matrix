# Agent LLM Wiki Matrix

**Compare coding agents and models on the same workload** using offline benchmark campaigns, then inspect reproducible evidence: metrics, fingerprints, failures, and provenance—without assuming live API spend.

!!! tip "Start here — compare benchmark runs"
    **[Compare benchmark runs](compare-benchmark-runs.md)** — problem statement, committed **synthetic/fixture** campaign packs, how to read scores and caveats, and the operator checklist (**run → validate → pack → compare → publish**).

    **Smallest public pack:** [`examples/campaign_result_packs/minimal_offline/`](https://github.com/sempervent/agent-llm-wiki-matrix/tree/main/examples/campaign_result_packs/minimal_offline) (`INDEX.md` inside).

## Operator publication workflow

| Step | Doc |
| --- | --- |
| **Comparison guide** | [Compare benchmark runs](compare-benchmark-runs.md) |
| **E2E checklist** | [Campaign result pack publication](workflows/campaign-result-pack-publication.md) · [Publication PDF](workflows/campaign-publication-pdf.md) |
| **CLI reference** | [Benchmark campaigns](workflows/benchmark-campaigns.md) — `campaign run`, `pack`, `compare-packs`, `compare` |
| **Single-run benchmarks** | [Benchmarking workflow](workflows/benchmarking.md) |
| **CI & validation** | [Verification](workflows/verification.md) — `alwm validate`, `just validate-artifacts`, `just ci` |
| **Examples** | [Examples index](examples/README.md) |

Use the left sidebar **Publication & reports (v0.2.5)** for the same pages in narrative order. **Audits**, **Architecture**, and **Tracking** are separate navigation areas for contributors and internal evidence—not the default reader path.

## Documentation site

This site is built with **[MkDocs](https://www.mkdocs.org/)** and **[Material for MkDocs](https://squidfunk.github.io/mkdocs-material/)**. Source of truth: repository `docs/` plus root `README.md`, `AGENTS.md`, and `CHANGELOG.md`.

**Handbook:** [Documentation site](workflows/docs-site.md) (nav, `just docs-build`, CI).

**Latest release:** [v0.2.5](releases/v0.2.5.md) · [Roadmap](roadmap/v0.2.5.md) · [Publication workflow audit](audits/v0.2.4-publication-workflow-audit.md).

## Milestones & releases

| | |
| --- | --- |
| **Latest release** | [v0.2.5](releases/v0.2.5.md) |
| **Prior release notes** | [v0.2.4](releases/v0.2.4.md) · [v0.2.3](releases/v0.2.3.md) · [v0.2.2](releases/v0.2.2.md) · [v0.2.1](releases/v0.2.1.md) |
| **Arc (fingerprints & campaigns)** | [v0.2.0 roadmap](roadmap/v0.2.0.md) |

## Browse by area

- **Workflows** — [Benchmarking](workflows/benchmarking.md), [reporting](workflows/reporting.md), [local dev](workflows/local-dev.md), [smoke](workflows/smoke.md), [multi-agent parallel](workflows/multi-agent-parallel.md).
- **Architecture** — [Data model](architecture/data-model.md), [browser](architecture/browser.md), [runtime](architecture/runtime.md).
- **Audits** — [Capability classification](audits/capability-classification.md), [schema drift inventory](audits/schema-drift-contracts-inventory.md).
- **Tracking** — [Campaign orchestration](tracking/campaign-orchestration.md), [v0.2.5 tracking (closed)](tracking/v0.2.5-campaign.md).

## Repository files on GitHub

- [README.md](https://github.com/sempervent/agent-llm-wiki-matrix/blob/main/README.md)
- [AGENTS.md](https://github.com/sempervent/agent-llm-wiki-matrix/blob/main/AGENTS.md)
- [CHANGELOG.md](https://github.com/sempervent/agent-llm-wiki-matrix/blob/main/CHANGELOG.md)

See [Contributing](contributing.md) for uv setup (`[dev,docs]`) and `just docs`.