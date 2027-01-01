"""Publication PDF generation from campaign / pack Markdown."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from agent_llm_wiki_matrix.artifacts import load_artifact_file
from agent_llm_wiki_matrix.benchmark.campaign_report_pdf import build_campaign_publication_pdf

_REPO = Path(__file__).resolve().parents[1]


def test_build_pdf_from_campaign_directory_copy(tmp_path: Path) -> None:
    src = _REPO / "examples/campaign_runs/minimal_offline"
    dst = tmp_path / "minimal_offline"
    shutil.copytree(src, dst)
    pdf_path, man_path, model = build_campaign_publication_pdf(dst)
    assert pdf_path.suffix == ".pdf"
    raw = pdf_path.read_bytes()
    assert raw.startswith(b"%PDF")
    assert man_path.is_file()
    load_artifact_file(man_path, "campaign_publication_pdf")
    assert model.input_kind == "campaign_directory"
    assert model.combined_markdown_sha256.startswith("sha256:")


def test_build_pdf_from_result_pack_copy(tmp_path: Path) -> None:
    src = _REPO / "examples/campaign_result_packs/minimal_offline"
    dst = tmp_path / "pack"
    shutil.copytree(src, dst)
    # Remove committed PDF outputs so generation is fresh
    (dst / "reports/campaign-publication.pdf").unlink(missing_ok=True)
    (dst / "reports/campaign-publication-pdf.json").unlink(missing_ok=True)
    pdf_path, man_path, model = build_campaign_publication_pdf(dst)
    assert pdf_path.read_bytes().startswith(b"%PDF")
    load_artifact_file(man_path, "campaign_publication_pdf")
    assert model.input_kind == "campaign_result_pack"


@pytest.mark.parametrize(
    "pack_dir",
    [
        _REPO / "examples/campaign_result_packs/minimal_offline",
    ],
)
def test_committed_pack_has_valid_publication_pdf_manifest(pack_dir: Path) -> None:
    man = pack_dir / "reports/campaign-publication-pdf.json"
    if not man.is_file():
        pytest.skip("no committed campaign-publication-pdf.json in this pack")
    load_artifact_file(man, "campaign_publication_pdf")
    pdf = pack_dir / "reports/campaign-publication.pdf"
    assert pdf.is_file()
    assert pdf.read_bytes().startswith(b"%PDF")
