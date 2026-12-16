"""Analysis of resale listings: titles, keywords, and price competitiveness."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable, Optional

CompletionFunc = Callable[[str, str, list[tuple[str, str]], float, float], tuple[str, str]]


@dataclass
class AnalysisResult:
    item: str
    condition: str
    category: str
    titles: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    suggested_price: Optional[str] = None
    price_reasoning: str = ""
    summary: str = ""
    model: str = ""
    endpoint: str = ""
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    )


def build_prompt(item: str, condition: str, category: str) -> str:
    return (
        "You analyze resale listings for sellers on eBay, Amazon, and similar marketplaces.\n"
        f"Item: {item}\n"
        f"Condition: {condition}\n"
        f"Category: {category}\n\n"
        "Return ONLY these sections, in this order:\n\n"
        "TITLES:\n"
        "1. <short, keyword-rich title>\n"
        "2. <short, keyword-rich title>\n"
        "3. <short, keyword-rich title>\n\n"
        "KEYWORDS:\n"
        "<comma-separated search keywords buyers would use>\n\n"
        "SUGGESTED PRICE:\n"
        "<a price range in dollars, e.g. $25 - $35>\n\n"
        "PRICE REASONING:\n"
        "<one or two sentences explaining the range based on typical used resale pricing>\n\n"
        "SUMMARY:\n"
        "<one sentence on why this listing should sell>\n"
    )


_HEADER_RE = re.compile(r"^(?P<name>[A-Z][A-Za-z ]+):\s*$", re.M)


def _section(text: str, name: str) -> str:
    pattern = re.compile(
        rf"^{re.escape(name)}:\s*(.*?)(?=\n[A-Z][A-Za-z ]+:\s*|\Z)",
        re.S | re.I | re.M,
    )
    match = pattern.search(text)
    return match.group(1).strip() if match else ""


def _parse_titles(text: str) -> list[str]:
    section = _section(text, "TITLES")
    titles: list[str] = []
    for line in section.splitlines():
        cleaned = re.sub(r"^\s*[\d\-\*•][\.)]?\s*", "", line).strip().strip('"')
        if cleaned:
            titles.append(cleaned)
    if not titles and section:
        titles = [section.strip().strip('"')]
    return titles[:3]


def _parse_keywords(text: str) -> list[str]:
    section = _section(text, "KEYWORDS")
    if not section:
        return []
    return [kw.strip() for kw in re.split(r"[,;/]", section) if kw.strip()]


def _parse_price(text: str) -> Optional[str]:
    section = _section(text, "SUGGESTED PRICE")
    if not section:
        return None
    match = re.search(r"\$?\s*\d+(?:\.\d+)?\s*(?:-|to|~)\s*\$?\s*\d+(?:\.\d+)?", section)
    return match.group(0) if match else section.strip()


def analyze(
    item: str,
    condition: str,
    category: str,
    completion: CompletionFunc,
    endpoint: str,
    model: str,
    timeout: float,
    temperature: float,
) -> AnalysisResult:
    """Run the full analysis: build prompt, call the model, parse the result."""
    prompt = build_prompt(item, condition, category)
    messages = [
        ("system", "You are a helpful resale listing analyst. Be concise and practical."),
        ("user", prompt),
    ]
    content, model_used = completion(endpoint, model, messages, timeout, temperature)

    return AnalysisResult(
        item=item,
        condition=condition,
        category=category,
        titles=_parse_titles(content),
        keywords=_parse_keywords(content),
        suggested_price=_parse_price(content),
        price_reasoning=_section(content, "PRICE REASONING"),
        summary=_section(content, "SUMMARY"),
        model=model_used,
        endpoint=endpoint,
    )


def analyze_with_client(
    item: str,
    condition: str,
    category: str,
    endpoint: str,
    model: str,
    timeout: float = 30.0,
    temperature: float = 0.3,
) -> AnalysisResult:
    """Analyze using the real HTTP client."""
    from .client import ChatMessage, chat_completion

    def completion(
        endpoint: str,
        model: str,
        messages: list[tuple[str, str]],
        timeout: float,
        temperature: float,
    ) -> tuple[str, str]:
        result = chat_completion(
            endpoint=endpoint,
            model=model,
            messages=[ChatMessage(role=role, content=content) for role, content in messages],
            timeout=timeout,
            temperature=temperature,
        )
        return result.content, result.model

    return analyze(item, condition, category, completion, endpoint, model, timeout, temperature)
