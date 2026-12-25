"""Command line interface: claimtrail check "<claim>" --domain example.com"""
from __future__ import annotations

import argparse
import json
import sys

from .core import Evidence, score_evidence
from .exa import ExaClient, ExaError

# Bundled sample so anyone can try the scorer with zero setup.
# These are illustrative results, clearly labelled as demo data.
DEMO_EVIDENCE = [
    Evidence(
        title="Example Protocol announces testnet rewards program",
        url="https://exampleprotocol.org/blog/rewards",
        snippet="Example Protocol testnet rewards are live for testnet participants.",
        published="2026-12-01",
    ),
    Evidence(
        title="Example Protocol testnet crosses 100k wallets",
        url="https://www.coindesk.com/tech/example-protocol-testnet",
        snippet="Example Protocol said its testnet rewards program passed 100,000 wallets.",
        published="2026-12-10",
    ),
    Evidence(
        title="Example Protocol (exampleprotocol) · GitHub",
        url="https://github.com/exampleprotocol",
        snippet="Open-source contracts and testnet tooling for Example Protocol.",
        published="2026-11-20",
    ),
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="claimtrail",
        description="Check a public claim against web evidence before you trust it.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="score a claim")
    check.add_argument("claim", help='e.g. "Example Protocol testnet rewards are live"')
    check.add_argument("--domain", help="official domain, e.g. exampleprotocol.org")
    check.add_argument("--results", type=int, default=10, help="search results to fetch")
    check.add_argument("--demo", action="store_true",
                       help="use bundled sample evidence (no API key needed)")
    check.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)

    if args.demo:
        evidence = DEMO_EVIDENCE
    else:
        try:
            evidence = ExaClient().search(args.claim, num_results=args.results)
        except ExaError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2

    verdict = score_evidence(args.claim, evidence, official_domain=args.domain)

    if args.json:
        print(json.dumps(verdict.to_dict(), indent=2))
        return 0

    print(f"Claim:   {verdict.claim}")
    print(f"Verdict: {verdict.level.upper()}  ({verdict.score}/100)")
    print(f"Sources: {verdict.sources} results, "
          f"{verdict.independent_sources} independent")
    for reason in verdict.reasons:
        print(f"  {reason}")
    if verdict.red_flags:
        print("  WARNING red flags found — read the sources yourself before acting.")
    print("\nClaimTrail scores evidence, it does not guarantee truth. "
          "Always open the sources.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
