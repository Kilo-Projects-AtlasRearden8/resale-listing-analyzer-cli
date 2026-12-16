"""Tests for the analyzer, using a canned completion function instead of a live endpoint."""

from __future__ import annotations

from resale_listing_analyzer.analyzer import analyze


CANNED = (
    "TITLES:\n"
    "1. Ninja Professional Blender - Used, Works Great\n"
    "2. Ninja BL660 Compact Blender with Single-Serve Cups\n"
    "3. Used Ninja Kitchen System Blender - Excellent Condition\n\n"
    "KEYWORDS:\n"
    "ninja blender, blender used, kitchen appliance, compact blender, ninja bl660\n\n"
    "SUGGESTED PRICE:\n"
    "$25 - $35\n\n"
    "PRICE REASONING:\n"
    "Used Ninja blenders typically sell between $25 and $40 depending on included cups and condition.\n\n"
    "SUMMARY:\n"
    "A keyword-rich title and competitive price range help this used blender sell faster.\n"
)


def fake_completion(endpoint, model, messages, timeout, temperature):
    assert endpoint == "http://mock.example/v1"
    assert model == "mock-model"
    assert any(role == "user" for role, _ in messages)
    return CANNED, model


def test_analyzer_parses_titles_keywords_price():
    result = analyze(
        item="Ninja blender, used, works well",
        condition="used",
        category="kitchen appliances",
        completion=fake_completion,
        endpoint="http://mock.example/v1",
        model="mock-model",
        timeout=10.0,
        temperature=0.3,
    )

    assert result.item == "Ninja blender, used, works well"
    assert result.condition == "used"
    assert result.category == "kitchen appliances"
    assert len(result.titles) == 3
    assert "Ninja Professional Blender" in result.titles[0]
    assert result.keywords == [
        "ninja blender",
        "blender used",
        "kitchen appliance",
        "compact blender",
        "ninja bl660",
    ]
    assert result.suggested_price == "$25 - $35"
    assert "typically sell between" in result.price_reasoning
    assert result.summary
    assert result.model == "mock-model"
    assert result.endpoint == "http://mock.example/v1"


def test_analyzer_handles_missing_sections():
    result = analyze(
        item="mystery item",
        condition="new",
        category="general",
        completion=lambda *_: ("TITLES:\n1. Only title\n", "mock-model"),
        endpoint="http://mock.example/v1",
        model="mock-model",
        timeout=10.0,
        temperature=0.3,
    )

    assert result.titles == ["Only title"]
    assert result.keywords == []
    assert result.suggested_price is None
    assert result.price_reasoning == ""
    assert result.summary == ""
