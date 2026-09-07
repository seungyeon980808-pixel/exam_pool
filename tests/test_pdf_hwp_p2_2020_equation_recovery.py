from __future__ import annotations

from pathlib import Path

import pytest

from app.pdf_hwp_pipeline import build_editable_draft, detect_items
from app.pdf_hwp_pipeline_models import DraftArtifact


ROOT = Path(__file__).resolve().parents[1]
SOURCE_CANDIDATES = (
    Path.home() / "Desktop" / "teach" / "시험문제" / "전체파일" / "p2_2020_06.pdf",
    ROOT / "PDF" / "p2_2020_06.pdf",
    ROOT / "data" / "pdf_hwp" / "job_68" / "source.pdf",
)


def _source() -> Path:
    for candidate in SOURCE_CANDIDATES:
        if candidate.is_file():
            return candidate
    pytest.skip("missing p2_2020_06 source PDF")


def _draft(item_number: int, output: Path) -> DraftArtifact:
    source = _source()
    item = next(row for row in detect_items(source).items if row.item_number == item_number)
    return build_editable_draft(source, item, output)


def _compact(draft: DraftArtifact) -> str:
    return draft.palette_markdown.replace(" ", "")


def test_real_q9_recovers_verified_frequency_symbols_and_sound_figure(tmp_path: Path) -> None:
    # Given: the 2020 June second-paper sound-source item using a subsetted HyhwpEQ f glyph.
    draft = _draft(9, tmp_path)

    # Then: formulas retain their subscripts and the editable draft owns one figure.
    text = _compact(draft)
    assert r"f_{B}=f_{0}" in text
    assert r"\수식{f_{A}}\수식{<f_{B}}" in text
    assert r"v=\frac{f_{0}-f_{A}}{f_{0}+f_{A}}v_{0}" in text
    assert len(draft.figure_assets) == 1
    assert draft.warnings == ()


def test_real_q14_recovers_verified_capacitor_symbols_and_two_figures(tmp_path: Path) -> None:
    # Given: the 2020 June second-paper dielectric item using U and kappa glyphs.
    draft = _draft(14, tmp_path)

    # Then: the energy ratio stays structural and both circuit figures are extracted.
    text = _compact(draft)
    assert r"\frac{U_{B}}{U_{A}}" in text
    assert r"\frac{1}{\kappa^{2}}" in text
    assert len(draft.figure_assets) == 2
    assert draft.warnings == ()


def test_real_q16_recovers_verified_capacitance_symbols_and_two_figures(tmp_path: Path) -> None:
    # Given: the 2020 June second-paper capacitor item using the HyhwpEQ C glyph.
    draft = _draft(16, tmp_path)

    # Then: capacitance formulas stay editable and both circuit figures are extracted.
    text = _compact(draft)
    assert r"\수식{C},\수식{2C}" in text
    assert r"\frac{4}{9}CV" in text
    assert r"\frac{2}{81}CV^{2}" in text
    assert len(draft.figure_assets) == 2
    assert draft.warnings == ()
