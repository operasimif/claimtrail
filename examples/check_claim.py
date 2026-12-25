"""Example: score a claim from your own script.

Run the demo path (no API key):  python3 examples/check_claim.py
Run live:                        EXA_API_KEY=... python3 examples/check_claim.py --live
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claimtrail import ExaClient, score_evidence
from claimtrail.cli import DEMO_EVIDENCE

CLAIM = "Example Protocol testnet rewards are live"

if "--live" in sys.argv:
    evidence = ExaClient().search(CLAIM)
else:
    evidence = DEMO_EVIDENCE

verdict = score_evidence(CLAIM, evidence, official_domain="exampleprotocol.org")
print(verdict.level, verdict.score)
for reason in verdict.reasons:
    print(" ", reason)
