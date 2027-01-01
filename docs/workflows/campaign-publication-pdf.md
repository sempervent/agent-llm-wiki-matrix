# Campaign publication PDF

First-class **publication PDF** for a finished **campaign directory** or **campaign result pack**. The PDF is stitched from the same **Markdown and JSON** the harness already wrote (`campaign-summary.md`, optional semantic + comparative reports)—not a parallel narrative.

**CLI:** `alwm benchmark campaign pdf <INPUT_DIR>`

**Outputs (default paths under the input root):**

| File | Role |
| --- | --- |
| `reports/campaign-publication.pdf` | Printable report |
| `reports/campaign-publication-pdf.json` | Provenance (`alwm validate … campaign_publication_pdf`) |

**Pack integration:** `--update-pack-manifest` patches `campaign-result-pack.json` with `artifacts.campaign_publication_pdf`, `campaign_publication_pdf_manifest`, adds `publication_pdf` to `optional_layers_present`, and refreshes `pack_identity_fingerprint`.

---

## Inputs

**Campaign result pack** — directory containing `campaign-result-pack.json` (paths taken from `artifacts.*`).

**Campaign directory** — finished `alwm benchmark campaign run` tree with `manifest.json` and default-relative paths (`campaign-summary.md`, `reports/campaign-report.md`, etc.).

At least **`campaign-summary.md`** must exist.

---

## What is in the PDF

1. **Title / metadata** — `campaign_id`, title, timestamps, definition path, `campaign_definition_fingerprint` from `manifest.json`.
2. **Experiment fingerprints** — six-axis table from the campaign manifest.
3. **Body (Markdown → HTML)** — in order, when present:
   - `campaign-summary.md` (executive **At a glance**, scores, FT / browser context as written by the harness)
   - `campaign-semantic-summary.md`
   - `reports/campaign-report.md`
4. **Artifact inventory** — table of key relative paths and whether each file existed at generation time.

**Provenance:** `campaign-publication-pdf.json` lists Markdown and JSON sources and `combined_markdown_sha256` over the **raw** UTF-8 Markdown file contents (joined with `---`), matching committed files.

---

## Commands

```bash
# From a campaign result pack (updates pack index when requested)
uv run alwm benchmark campaign pdf examples/campaign_result_packs/minimal_offline --update-pack-manifest

# From a raw campaign output directory (writes under that tree)
uv run alwm benchmark campaign pdf examples/campaign_runs/minimal_offline

# Custom output paths (relative to INPUT_DIR)
uv run alwm benchmark campaign pdf path/to/pack --pdf out/my-report.pdf --manifest out/my-report-pdf.json
```

**Dependencies:** `markdown` and `fpdf2` (included in **`[dev]`** / **`[pdf]`** extras in `pyproject.toml`).

---

## Validation

```bash
alwm validate reports/campaign-publication-pdf.json campaign_publication_pdf
alwm benchmark campaign pack-check .   # when optional PDF paths are recorded on the pack
```

---

## Known limitations

- **fpdf2 HTML** does not support every HTML/Markdown construct. Table cells cannot nest `<code>`; the generator **unwraps** `<code>` / flattens `<pre>` before rendering. **Unicode** punctuation outside Windows-1252 may be **replaced** for core PDF fonts—source Markdown on disk is unchanged; the manifest `notes` field calls this out.
- **Not a pixel-perfect** replica of GitHub-rendered Markdown; treat the PDF as a **handout** and keep **Markdown + JSON** as canonical.
- **CI:** PDF generation uses pure-Python dependencies (`fpdf2`); no Cairo/wkhtmltopdf/pandoc required.

---

## See also

- [Campaign result pack publication](campaign-result-pack-publication.md)
- [Benchmark campaigns](benchmark-campaigns.md)
- [Verification](verification.md)
