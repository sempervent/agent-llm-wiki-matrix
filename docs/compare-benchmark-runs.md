# Compare benchmark runs

**Problem:** You need to compare **coding agents and models** on the **same workload** and inspect **reproducible evidence**—not slide decks or one-off screenshots.

**What this repository provides:** offline **benchmark campaigns** (fixture/mock backends by default), structured **metrics**, explicit **fingerprints** for what was held constant vs what varied, **failure** tags, optional **cost hints** (`token_budget`, timing in manifests), and **provenance** (definition paths, git commit, fixture mode).

**No paid APIs required** for the paths documented here: committed examples use **`ALWM_FIXTURE_MODE=1`** and mock providers unless you opt into live integration.

## Inspectable example (start here)

| Artifact | Path in repo | What it shows |
| --- | --- | --- |
| **Single-run campaign** | [`examples/campaign_runs/minimal_offline/`](https://github.com/sempervent/agent-llm-wiki-matrix/tree/main/examples/campaign_runs/minimal_offline) | One suite, deterministic mock backend—smallest finished tree |
| **Multi-suite campaign** | [`examples/campaign_runs/multi_suite/`](https://github.com/sempervent/agent-llm-wiki-matrix/tree/main/examples/campaign_runs/multi_suite) | Two suites; sweep spreads and mode-gap signals in summaries |
| **Publication pack** | [`examples/campaign_result_packs/minimal_offline/`](https://github.com/sempervent/agent-llm-wiki-matrix/tree/main/examples/campaign_result_packs/minimal_offline) | Frozen bundle + [`INDEX.md`](https://github.com/sempervent/agent-llm-wiki-matrix/blob/main/examples/campaign_result_packs/minimal_offline/INDEX.md) for reviewers |
| **Pack-vs-pack compare** | [`examples/campaign_result_packs/compare_minimal_vs_multi/`](https://github.com/sempervent/agent-llm-wiki-matrix/tree/main/examples/campaign_result_packs/compare_minimal_vs_multi) | `pack-compare-report.md` — **At a glance** + **Analysis deltas** |
| **Campaign-vs-campaign compare** | [`examples/campaign_compares/minimal_offline_vs_multi_suite/`](https://github.com/sempervent/agent-llm-wiki-matrix/tree/main/examples/campaign_compares/minimal_offline_vs_multi_suite) | `campaign-compare-report.md` without assembling packs first |

Open **`campaign-summary.md`** and **`reports/campaign-report.md`** inside a run or pack for scores, fingerprint-axis interpretation, and **FT-*** failure tags. Compare reports call out when evidence is **weak** or campaigns are **not paired**—read **`## At a glance`** before treating deltas as causal.

## Operator path (run → validate → pack → compare → publish)

Full checklist: **[Campaign result pack publication](workflows/campaign-result-pack-publication.md)**.

```bash
# 1. Run (offline default)
uv run alwm benchmark campaign run \
  --definition examples/campaigns/v1/minimal_offline.v1.yaml \
  --output-dir examples/campaign_runs/minimal_offline

# 2. Validate
uv run alwm validate examples/campaign_runs/minimal_offline/manifest.json campaign_manifest

# 3. Pack
uv run alwm benchmark campaign pack examples/campaign_runs/minimal_offline \
  -o /tmp/my-pack --pack-id minimal-offline

# 4. Compare two packs OR two raw campaign dirs
uv run alwm benchmark campaign compare-packs \
  examples/campaign_result_packs/minimal_offline \
  examples/campaign_result_packs/multi_suite \
  -o /tmp/pack-compare --repo-root .

uv run alwm benchmark campaign compare \
  examples/campaign_runs/minimal_offline \
  examples/campaign_runs/multi_suite \
  -o /tmp/campaign-compare --repo-root .
```

CLI reference: **[Benchmark campaigns](workflows/benchmark-campaigns.md)** · single-run matrices: **[Benchmarking workflow](workflows/benchmarking.md)**.

## How to read results (without over-claiming)

| Signal | Where | Caveat |
| --- | --- | --- |
| **Held constant** | Six-axis **`comparison_fingerprints`** on each run manifest; campaign **`campaign_experiment_fingerprints`** | Mismatch on an axis means you are **not** comparing like-for-like on that axis |
| **Scores & rubrics** | `cells/`, matrices, campaign summaries | Different suites or providers → **non-comparable** pooled means unless fingerprints align |
| **Judge / semantic instability** | `campaign-semantic-summary.md` | May be **zero** on deterministic-only campaigns |
| **Failures** | Comparative report **failure atlas**, **FT-*** rows in compare **Analysis deltas** | Count movement ≠ root-cause proof |
| **Cost / time** | `token_budget` / `time_budget_seconds` in definitions (hints); manifest timing fields | Harness records hints; does not enforce budgets or bill APIs in fixture mode |
| **Provenance** | Pack **`INDEX.md`**, campaign manifest git fields, `fixture_mode_forced` | Regenerate with fixed `--created-at` when committing new examples |

## Navigation

- **Operators & reviewers** — sidebar **Publication & reports (v0.2.5)** (this page is listed first).
- **Contributors & audits** — sidebar **Audits**, **Architecture**, and root **[AGENTS.md](https://github.com/sempervent/agent-llm-wiki-matrix/blob/main/AGENTS.md)** on GitHub.