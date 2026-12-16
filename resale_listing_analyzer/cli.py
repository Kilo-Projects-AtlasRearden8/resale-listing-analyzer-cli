"""Command-line interface for the resale listing analyzer."""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

from .analyzer import analyze_with_client
from .config import DEFAULT_ENDPOINT, DEFAULT_MODEL, DEFAULT_TIMEOUT, DEFAULT_TEMPERATURE, load_config
from .report import write_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="resale-analyzer",
        description="Analyze a resale listing (titles, keywords, price) using a local LLM endpoint.",
    )
    parser.add_argument("--item", required=True, help="Description of the item to list for resale.")
    parser.add_argument("--condition", default="used", help="Item condition (default: used).")
    parser.add_argument("--category", default="general", help="Item category (default: general).")
    parser.add_argument("--endpoint", default=None, help="LLM endpoint URL (default: http://localhost:11434/v1).")
    parser.add_argument("--model", default=None, help="Model name (default: llama3).")
    parser.add_argument("--timeout", type=float, default=None, help="Request timeout in seconds (default: 30).")
    parser.add_argument(
        "--temperature", type=float, default=None, help="Sampling temperature (default: 0.3)."
    )
    parser.add_argument(
        "--output", default="reports", help="Directory for saved reports (default: reports)."
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    config = load_config()
    endpoint = args.endpoint or config.endpoint
    model = args.model or config.model
    timeout = args.timeout if args.timeout is not None else config.timeout
    temperature = (
        args.temperature if args.temperature is not None else config.temperature
    )

    try:
        result = analyze_with_client(
            item=args.item,
            condition=args.condition,
            category=args.category,
            endpoint=endpoint,
            model=model,
            timeout=timeout,
            temperature=temperature,
        )
    except Exception as exc:  # keep the CLI honest about endpoint failures
        print(f"error: {exc}", file=sys.stderr)
        return 1

    path = write_report(result, output_dir=args.output)
    print(f"Report saved to: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
