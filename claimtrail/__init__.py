"""ClaimTrail: check a public claim against web evidence before you trust it."""

from .core import Evidence, Verdict, score_evidence, RED_FLAGS
from .exa import ExaClient, ExaError

__all__ = ["Evidence", "Verdict", "score_evidence", "RED_FLAGS", "ExaClient", "ExaError"]
__version__ = "0.1.0"
