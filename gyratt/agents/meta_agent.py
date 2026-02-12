from __future__ import annotations
import os
from ..models import LaunchSignal

# Current trending meta clusters on Solana
META_CLUSTERS: dict[str, set[str]] = {
    "ai":      {"ai", "agent", "gpt", "llm", "bot", "neural", "agi", "model", "claude", "think"},
    "animals": {"cat", "rat", "frog", "bear", "wolf", "ape", "dog", "fish", "owl", "fox"},
    "culture": {"based", "sigma", "chad", "giga", "mega", "ultra", "god", "king", "lord", "goat"},
    "solana":  {"sol", "solana", "bonk", "jup", "pump", "ray", "drift", "mean"},
    "meme":    {"moon", "gem", "fire", "wen", "ser", "gm", "wagmi", "ngmi", "fren", "degen"},
}

NOISE_WORDS = {"inu", "elon", "safe", "doge2", "test", "copy", "fork", "fake", "v2", "2025"}

_META_SCORE_PER_CLUSTER = 18.0
_MAX_CLUSTERS = 5


class MetaAgent:
    """Scores meta alignment — how well the token fits current trending themes."""

    def __init__(self, api_key: str | None = None) -> None:
        self._key = api_key or os.getenv("ANTHROPIC_API_KEY", "")

    def meta_lock(self, sig: LaunchSignal) -> float:
        if self._key:
            try:
                return self._llm_meta(sig)
            except Exception:
                pass
        return self._heuristic_meta(sig)

    def matched_clusters(self, sig: LaunchSignal) -> list[str]:
        words = set((sig.name + " " + sig.ticker).lower().split())
        return [cluster for cluster, kws in META_CLUSTERS.items() if words & kws]

    # ------------------------------------------------------------------
    def _heuristic_meta(self, sig: LaunchSignal) -> float:
        words = set((sig.name + " " + sig.ticker).lower().split())
        s = 30.0

        # noise penalty first
        if words & NOISE_WORDS:
            s -= 25

        # score per matched cluster
        hits = sum(1 for kws in META_CLUSTERS.values() if words & kws)
        s += hits * _META_SCORE_PER_CLUSTER

        # ticker length sweet spot: 3-5 chars
        t = sig.ticker.upper()
        if 3 <= len(t) <= 5:
            s += 10
        elif len(t) > 8:
            s -= 10

        return max(0.0, min(100.0, s))

    def _llm_meta(self, sig: LaunchSignal) -> float:
        import anthropic
        client = anthropic.Anthropic(api_key=self._key)
        clusters = ", ".join(META_CLUSTERS.keys())
        prompt = (
            f"Rate meta alignment for a Solana meme token.\n"
            f"Name: {sig.name}, Ticker: {sig.ticker}\n"
            f"Trending meta clusters: {clusters}\n"
            f"Return a single integer 0-100."
        )
        msg = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=8,
            messages=[{"role": "user", "content": prompt}],
        )
        return float("".join(c for c in msg.content[0].text if c.isdigit() or c == ".") or "50")
