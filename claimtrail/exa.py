"""Minimal Exa Search API client (standard library only).

ClaimTrail's whole point is evidence from the live web, so search is
not optional decoration: without results there is nothing to score.
Exa is used because it returns clean titles, URLs, snippets, and
published dates in one call, which is exactly what the scorer needs.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from .core import Evidence

API_URL = "https://api.exa.ai/search"


class ExaError(RuntimeError):
    pass


class ExaClient:
    def __init__(self, api_key: str | None = None, timeout: float = 20.0):
        self.api_key = api_key or os.environ.get("EXA_API_KEY", "")
        self.timeout = timeout

    def search(self, query: str, num_results: int = 10) -> list[Evidence]:
        if not self.api_key:
            raise ExaError(
                "EXA_API_KEY is not set. Get a key at https://dashboard.exa.ai "
                "or run with --demo to see the scorer on bundled sample data."
            )
        payload = json.dumps({
            "query": query,
            "numResults": num_results,
            "contents": {"text": {"maxCharacters": 600}},
        }).encode()
        request = urllib.request.Request(
            API_URL,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            raise ExaError(f"Exa API returned HTTP {exc.code}") from exc
        except urllib.error.URLError as exc:
            raise ExaError(f"Could not reach Exa API: {exc.reason}") from exc

        evidence = []
        for item in data.get("results", []):
            evidence.append(Evidence(
                title=item.get("title") or "",
                url=item.get("url") or "",
                snippet=(item.get("text") or "")[:600],
                published=item.get("publishedDate"),
            ))
        return evidence
