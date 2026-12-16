"""Tests for the local report writer."""

from __future__ import annotations

from resale_listing_analyzer.analyzer import AnalysisResult
from resale_listing_analyzer.report import write_report


def test_report_writes_file_with_expected_content(tmp_path):
    result = AnalysisResult(
        item="Ninja blender",
        condition="used",
        category="kitchen appliances",
        titles=["Ninja Blender - Used", "Ninja BL660 Blender"],
        keywords=["ninja blender", "used blender"],
        suggested_price="$25 - $35",
        price_reasoning="Used blenders sell in this range.",
        summary="This listing should sell.",
        model="mock-model",
        endpoint="http://mock.example/v1",
    )

    path = write_report(result, output_dir=str(tmp_path))

    assert path.exists()
    assert path.name.startswith("resale-report-ninja-blender-")
    assert path.suffix == ".md"

    text = path.read_text(encoding="utf-8")
    assert "# Resale Listing Analysis Report" in text
    assert "Ninja blender" in text
    assert "Ninja Blender - Used" in text
    assert "ninja blender, used blender" in text
    assert "$25 - $35" in text
    assert "Used blenders sell in this range." in text
    assert "This listing should sell." in text
    assert "mock-model" in text
    assert "Asdale Dynamics, LLC" in text
