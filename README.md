# ClaimTrail

**Check a public claim against web evidence before you trust it.**

Airdrop and crypto claims spread fast: "testnet rewards are live",
"claim closes Friday", "official mint is open". Most are fine. Some are
phishing pages wearing a project's name. ClaimTrail searches the live
web for evidence about a claim and scores what it finds — transparently,
point by point, so you can see *why* it trusts or distrusts a claim
instead of taking a black box's word for it.

## Quick start (no API key)

```bash
git clone https://github.com/operasimif/claimtrail
cd claimtrail
python3 -m claimtrail check "Example Protocol testnet rewards are live" \
    --domain exampleprotocol.org --demo
```

```
Claim:   Example Protocol testnet rewards are live
Verdict: STRONG  (100/100)
Sources: 3 results, 2 independent
  +30 official domain exampleprotocol.org appears in results
  +25 independent corroboration from coindesk.com, github.com
  +20 source diversity: 3 distinct domains
  +15 at least one result published within 180 days
  +10 results mention claim terms: example, live, protocol, rewards, testnet
```

## Real searches (Exa)

ClaimTrail uses the [Exa Search API](https://exa.ai) for live web
evidence — clean titles, URLs, snippets, and published dates in one
call, which is exactly what the scorer needs.

```bash
export EXA_API_KEY=your_key_here   # https://dashboard.exa.ai
python3 -m claimtrail check "Protocol X airdrop claim is open" --domain protocolx.io
python3 -m claimtrail check "Protocol X airdrop claim is open" --domain protocolx.io --json
```

No dependencies beyond the Python 3.10+ standard library.

## How scoring works

Every point is explained in the output. Maximum 100:

| Signal | Points |
|---|---|
| Official domain appears in results | +30 |
| Independent corroboration (news, .org/.gov/.edu, GitHub) | +25 |
| Source diversity (3+ distinct domains) | +20 |
| A result published within 180 days | +15 |
| Results mention the claim's key terms | +10 |
| Red-flag phrases ("seed phrase", "guaranteed profit", "double your"…) | −25 each, max −50 |

Verdicts: **strong** ≥75 · **moderate** ≥50 · **weak** ≥25 ·
**unsupported** <25 · **risky** when red flags appear with a low score.

ClaimTrail scores *evidence*, it does not guarantee truth. Always open
the sources yourself before connecting a wallet or sending funds.

## Library use

```python
from claimtrail import ExaClient, score_evidence

evidence = ExaClient().search("Protocol X airdrop claim is open")
verdict = score_evidence(
    "Protocol X airdrop claim is open", evidence,
    official_domain="protocolx.io")
print(verdict.level, verdict.score, verdict.reasons)
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Roadmap

- More claim templates (mint open, claim deadline, token launch)
- Domain-age and lookalike-domain checks
- Indonesian-language claim support
- A public demo page for non-technical users

## License

MIT — see [LICENSE](LICENSE). Use it, fork it, ship it.
