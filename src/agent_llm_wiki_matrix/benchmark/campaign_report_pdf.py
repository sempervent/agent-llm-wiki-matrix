"""Publication PDF from completed campaign directories or campaign result packs.

Stitches existing Markdown (``campaign-summary.md``, semantic + comparative reports when present)
into HTML fragments and renders PDF via ``fpdf2`` (pure Python). Provenance is recorded in
``campaign-publication-pdf.json`` (kind ``campaign_publication_pdf``).
"""

from __future__ import annotations

import hashlib
import html
import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

import markdown  # type: ignore[import-untyped]

from agent_llm_wiki_matrix import __version__
from agent_llm_wiki_matrix.artifacts import load_artifact_file
from agent_llm_wiki_matrix.benchmark.campaign_result_pack import compute_pack_identity_fingerprint
from agent_llm_wiki_matrix.benchmark.persistence import write_json_sorted
from agent_llm_wiki_matrix.models import (
    BenchmarkCampaignManifest,
    CampaignPublicationPdfV1,
    CampaignResultPackArtifacts,
    CampaignResultPackV1,
)

_DEFAULT_PDF_REL = Path("reports/campaign-publication.pdf")
_DEFAULT_MANIFEST_REL = Path("reports/campaign-publication-pdf.json")

_MD_EXTENSIONS = [
    "markdown.extensions.tables",
    "markdown.extensions.fenced_code",
    "markdown.extensions.nl2br",
]

# fpdf2's HTML renderer uses core PDF fonts (Windows-1252). Fold common Unicode punctuation
# from Markdown so PDFs render without embedding TTFs. Source Markdown files stay unchanged.
_UNICODE_FOLD: tuple[tuple[str, str], ...] = (
    ("\u2014", "--"),  # em dash
    ("\u2013", "-"),  # en dash
    ("\u2018", "'"),
    ("\u2019", "'"),
    ("\u201c", '"'),
    ("\u201d", '"'),
    ("\u2026", "..."),
    ("\u00a0", " "),
    ("\u2192", "->"),
)


def _fold_text_for_fpdf_html(html: str) -> str:
    out = html
    for src, dst in _UNICODE_FOLD:
        out = out.replace(src, dst)
    return out.encode("cp1252", errors="replace").decode("cp1252")


def _simplify_html_for_fpdf(html: str) -> str:
    """fpdf2's HTML table cells do not support nested ``<code>``/``<pre>``; unwrap to plain text."""
    h = re.sub(r"<code[^>]*>(.*?)</code>", r"\1", html, flags=re.DOTALL | re.IGNORECASE)
    h = re.sub(r"<pre[^>]*>(.*?)</pre>", r"<p>\1</p>", h, flags=re.DOTALL | re.IGNORECASE)
    return h


def _utc_iso() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_joined(parts: list[str]) -> str:
    joined = "\n\n---\n\n".join(parts)
    digest = hashlib.sha256(joined.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def _read_utf8(path: Path) -> str | None:
    if not path.is_file():
        return None
    return path.read_text(encoding="utf-8")


def _md_to_html_fragment(text: str) -> str:
    md = markdown.Markdown(extensions=_MD_EXTENSIONS)
    return str(md.convert(text))


def _strip_initial_h1(md_text: str) -> str:
    """Avoid duplicate titles when the stitched file already leads with # …"""
    return re.sub(r"^#\s+[^\n]+\n+", "", md_text.strip(), count=1, flags=re.MULTILINE)


@dataclass
class _Layout:
    kind: Literal["campaign_directory", "campaign_result_pack"]
    pack: CampaignResultPackV1 | None
    root: Path


def _detect_layout(root: Path) -> _Layout:
    pack_json = root / "campaign-result-pack.json"
    if pack_json.is_file():
        raw = json.loads(pack_json.read_text(encoding="utf-8"))
        pack = CampaignResultPackV1.model_validate(raw)
        return _Layout("campaign_result_pack", pack, root.resolve())
    manifest = root / "manifest.json"
    if not manifest.is_file():
        msg = f"expected campaign-result-pack.json or manifest.json under {root}"
        raise FileNotFoundError(msg)
    load_artifact_file(manifest, "campaign_manifest")
    return _Layout("campaign_directory", None, root.resolve())


def _artifact_paths(root: Path, layout: _Layout) -> CampaignResultPackArtifacts:
    """Resolved paths like a pack (campaign tree uses the same defaults)."""
    if layout.pack is not None:
        return layout.pack.artifacts
    return CampaignResultPackArtifacts()


def _input_label(root: Path) -> str:
    try:
        repo = Path.cwd()
        return str(root.resolve().relative_to(repo.resolve()))
    except ValueError:
        return str(root.resolve())


def _title_html(manifest: BenchmarkCampaignManifest, json_sources: list[str]) -> str:
    cef = manifest.campaign_experiment_fingerprints
    fp_rows = ""
    if cef is not None:
        d = cef.model_dump(mode="json")
        for k, v in sorted(d.items()):
            fp_rows += (
                f"<tr><td><code>{html.escape(k)}</code></td>"
                f"<td>{html.escape(str(v))}</td></tr>"
            )
    def_fp = html.escape(manifest.campaign_definition_fingerprint or "")
    meta_rows = (
        f"<tr><td>campaign_id</td><td><code>{html.escape(manifest.campaign_id)}</code></td></tr>"
        f"<tr><td>title</td><td>{html.escape(manifest.title)}</td></tr>"
        f"<tr><td>created_at</td><td><code>{html.escape(manifest.created_at)}</code></td></tr>"
        f"<tr><td>definition_source_relpath</td><td><code>{html.escape(manifest.definition_source_relpath)}</code></td></tr>"
        f"<tr><td>campaign_definition_fingerprint</td><td><code>{def_fp}</code></td></tr>"
    )
    sources = ", ".join(json_sources) if json_sources else "(none)"
    return f"""<div class="title-page">
<h1 class="doc-title">{html.escape(manifest.campaign_id)}</h1>
<p class="subtitle">Campaign publication PDF — structured from committed Markdown/JSON.</p>
<h2>Identity &amp; provenance</h2>
<table class="meta">
{meta_rows}
</table>
<h2>Experiment fingerprints (six axes)</h2>
<table class="meta">
{fp_rows or "<tr><td colspan='2'><em>(no experiment fingerprints on manifest)</em></td></tr>"}
</table>
<p class="small">JSON sources consulted for this cover: <code>{html.escape(sources)}</code></p>
</div>"""


def _inventory_table(root: Path, art: CampaignResultPackArtifacts, layout: _Layout) -> str:
    rows: list[str] = []
    candidates = [
        art.campaign_manifest,
        art.campaign_summary_json,
        art.campaign_summary_md,
        art.campaign_semantic_summary_json,
        art.campaign_semantic_summary_md,
        art.campaign_comparative_report_md,
        art.campaign_analysis_json,
        art.campaign_dry_run_json,
        art.campaign_result_pack_json,
        art.index_md,
        art.campaign_publication_pdf,
        art.campaign_publication_pdf_manifest,
    ]
    if layout.kind == "campaign_result_pack":
        candidates.append("campaign-result-pack.json")
    seen: set[str] = set()
    for rel in candidates:
        if not rel or rel in seen:
            continue
        seen.add(rel)
        p = root / rel
        ok = "yes" if p.is_file() else "no"
        rows.append(
            f"<tr><td><code>{html.escape(rel)}</code></td><td>{html.escape(ok)}</td></tr>",
        )
    body = "\n".join(rows) if rows else "<tr><td colspan='2'>—</td></tr>"
    return (
        f"""<h1 id="artifact-inventory">Artifact inventory</h1>
<p class="small">Key files under this campaign or pack root """
        f"""(existence at generation time).</p>
<table class="meta"><thead><tr><th>Relative path</th><th>Present</th></tr>"""
        f"</thead><tbody>{body}</tbody></table>"
    )


def _html_to_pdf_bytes(html: str) -> bytes:
    """Render HTML to PDF using fpdf2 (no system Cairo / ReportLab SVG stack)."""
    try:
        from fpdf import FPDF
    except ImportError as e:
        msg = (
            "PDF generation requires optional dependencies: pip install markdown fpdf2 "
            "(included in .[dev] or .[pdf])"
        )
        raise ImportError(msg) from e

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()
    pdf.write_html(_fold_text_for_fpdf_html(_simplify_html_for_fpdf(html)))
    out = pdf.output()
    if isinstance(out, str):
        return out.encode("latin-1")
    if isinstance(out, bytearray):
        return bytes(out)
    return out


def build_campaign_publication_pdf(
    input_root: Path,
    *,
    pdf_relpath: Path | None = None,
    manifest_relpath: Path | None = None,
) -> tuple[Path, Path, CampaignPublicationPdfV1]:
    """Build PDF + provenance JSON. Returns ``(pdf_path, manifest_path, model)``."""
    root = input_root.resolve()
    layout = _detect_layout(root)
    art = _artifact_paths(root, layout)
    pdf_rel = pdf_relpath or _DEFAULT_PDF_REL
    man_rel = manifest_relpath or _DEFAULT_MANIFEST_REL
    pdf_path = root / pdf_rel
    manifest_path = root / man_rel
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    cm_path = root / art.campaign_manifest
    cm = load_artifact_file(cm_path, "campaign_manifest")
    if not isinstance(cm, BenchmarkCampaignManifest):
        msg = "expected BenchmarkCampaignManifest"
        raise TypeError(msg)

    md_chunks: list[tuple[str, str, str]] = []
    for rel, label in (
        (art.campaign_summary_md, "Campaign summary"),
        (art.campaign_semantic_summary_md, "Semantic instability & confidence"),
        (art.campaign_comparative_report_md, "Comparative report (executive + axes)"),
    ):
        if not rel:
            continue
        raw = _read_utf8(root / rel)
        if raw is None:
            continue
        body = raw.strip()
        if label == "Campaign summary":
            body = _strip_initial_h1(body)
        md_chunks.append((rel, label, body))

    if not md_chunks:
        msg = f"no Markdown sources found under {root} (need at least {art.campaign_summary_md})"
        raise FileNotFoundError(msg)

    md_relpaths = [c[0] for c in md_chunks]
    combined_sha = _sha256_joined([(root / r).read_text(encoding="utf-8") for r in md_relpaths])
    md_parts = [f"## {label}\n\n{body}" for _, label, body in md_chunks]

    json_sources: list[str] = [
        str(Path(art.campaign_manifest)),
        str(Path(art.campaign_summary_json)),
    ]
    if art.campaign_semantic_summary_json:
        json_sources.append(art.campaign_semantic_summary_json)
    if art.campaign_analysis_json:
        json_sources.append(art.campaign_analysis_json)
    if layout.kind == "campaign_result_pack":
        json_sources.insert(0, art.campaign_result_pack_json)

    title = _title_html(cm, json_sources)
    body_html = "\n".join(_md_to_html_fragment(block) for block in md_parts)
    appendix = _inventory_table(root, art, layout)
    notes = (
        "fpdf2 HTML renderer; Unicode punctuation folded toward Windows-1252 for core fonts. "
        "Wide tables may paginate awkwardly; Markdown stays canonical."
    )

    stitch_note = (
        "The following sections are stitched from the same Markdown files the harness wrote; "
        "semantic instability, browser evidence, and failure-tag narratives appear where those "
        "reports include them."
    )

    doc = f"""<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta charset="utf-8" />
<style>
@page {{ size: a4; margin: 1.5cm; }}
body {{ font-family: Helvetica, Arial, sans-serif; font-size: 10pt; color: #111; }}
h1 {{ font-size: 16pt; page-break-before: always; }}
h1.doc-title {{ page-break-before: avoid; font-size: 20pt; }}
.title-page h1, .title-page h2 {{ page-break-after: avoid; }}
.subtitle {{ font-size: 11pt; color: #444; }}
.small {{ font-size: 8.5pt; color: #555; }}
table.meta {{ width: 100%; border-collapse: collapse; margin: 0.5em 0; font-size: 9pt; }}
table.meta td {{ border: 1px solid #ccc; padding: 4px; vertical-align: top; }}
table.meta thead td {{ font-weight: bold; background: #f5f5f5; }}
pre {{ background: #f8f8f8; padding: 6px; overflow-wrap: anywhere; font-size: 8.5pt; }}
code {{ font-family: Consolas, monospace; font-size: 8.5pt; }}
</style>
</head>
<body>
{title}
<h1 id="executive-and-scores">Executive summary, scores, instability, browser &amp; FT context</h1>
<p class="small">{html.escape(stitch_note)}</p>
{body_html}
{appendix}
</body>
</html>"""

    pdf_bytes = _html_to_pdf_bytes(doc)
    if not pdf_bytes.startswith(b"%PDF"):
        msg = "PDF output missing %PDF header"
        raise RuntimeError(msg)
    pdf_path.write_bytes(pdf_bytes)

    model = CampaignPublicationPdfV1(
        generated_at=_utc_iso(),
        alwm_version=__version__,
        input_kind=layout.kind,
        input_root=_input_label(root),
        pdf_file=str(pdf_rel.as_posix()),
        manifest_file=str(man_rel.as_posix()),
        markdown_sources=md_relpaths,
        json_sources=json_sources,
        combined_markdown_sha256=combined_sha,
        notes=notes,
    )
    write_json_sorted(manifest_path, json.loads(model.model_dump_json()))
    load_artifact_file(manifest_path, "campaign_publication_pdf")
    return pdf_path, manifest_path, model


def update_pack_manifest_for_publication_pdf(
    pack_dir: Path,
    *,
    pdf_relpath: Path | None = None,
    manifest_relpath: Path | None = None,
) -> Path:
    """Patch ``campaign-result-pack.json`` with PDF paths and refresh fingerprint."""
    root = pack_dir.resolve()
    pack_json = root / "campaign-result-pack.json"
    if not pack_json.is_file():
        msg = f"not a campaign result pack (missing {pack_json})"
        raise FileNotFoundError(msg)
    raw = json.loads(pack_json.read_text(encoding="utf-8"))
    pack = CampaignResultPackV1.model_validate(raw)
    pdf_r = (pdf_relpath or _DEFAULT_PDF_REL).as_posix()
    man_r = (manifest_relpath or _DEFAULT_MANIFEST_REL).as_posix()
    new_art = pack.artifacts.model_copy(
        update={
            "campaign_publication_pdf": pdf_r,
            "campaign_publication_pdf_manifest": man_r,
        },
    )
    layers = sorted({*(pack.optional_layers_present or []), "publication_pdf"})
    new_pack = pack.model_copy(update={"artifacts": new_art, "optional_layers_present": layers})
    new_fp = compute_pack_identity_fingerprint(new_pack)
    final = new_pack.model_copy(update={"pack_identity_fingerprint": new_fp})
    write_json_sorted(pack_json, json.loads(final.model_dump_json()))
    return pack_json
