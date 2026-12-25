import unittest
from datetime import date

from claimtrail import Evidence, score_evidence

TODAY = date(2026, 12, 25)


class ScoreEvidenceTests(unittest.TestCase):
    def test_strong_claim(self):
        evidence = [
            Evidence("Protocol rewards live", "https://protocol.org/blog",
                     "Protocol testnet rewards are live", "2026-12-01"),
            Evidence("Protocol rewards covered", "https://www.coindesk.com/x",
                     "Protocol testnet rewards program", "2026-12-10"),
            Evidence("protocol · GitHub", "https://github.com/protocol",
                     "testnet rewards tooling", "2026-11-01"),
        ]
        verdict = score_evidence(
            "Protocol testnet rewards are live", evidence,
            official_domain="protocol.org", today=TODAY)
        self.assertEqual(verdict.level, "strong")
        self.assertGreaterEqual(verdict.score, 75)
        self.assertEqual(verdict.independent_sources, 2)

    def test_scam_claim_is_risky(self):
        evidence = [
            Evidence("Claim now", "https://free-airdrop-claim.example.xyz",
                     "Enter your seed phrase, guaranteed profit, double your ETH",
                     "2026-12-24"),
        ]
        verdict = score_evidence(
            "Free airdrop claim", evidence,
            official_domain="protocol.org", today=TODAY)
        self.assertEqual(verdict.level, "risky")
        self.assertIn("seed phrase", verdict.red_flags)

    def test_no_evidence_is_unsupported(self):
        verdict = score_evidence("Something happened", [], today=TODAY)
        self.assertEqual(verdict.level, "unsupported")
        self.assertEqual(verdict.score, 0)

    def test_every_point_is_explained(self):
        evidence = [Evidence("T", "https://a.example.com", "claim terms here")]
        verdict = score_evidence("claim terms", evidence, today=TODAY)
        self.assertTrue(verdict.reasons)
        for reason in verdict.reasons:
            self.assertRegex(reason, r"^[+-]\d+ ")


if __name__ == "__main__":
    unittest.main()
