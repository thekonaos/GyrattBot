from __future__ import annotations
from ..models import LaunchSignal

HYPE_WORDS  = {"moon", "god", "king", "gem", "fire", "pump", "goat", "mega", "giga", "ultra"}
DEGEN_WORDS = {"wen", "ser", "gm", "wagmi", "degen", "based", "chad", "sigma", "fren", "pepe"}
DEAD_WORDS  = {"safe", "inu", "elon", "test", "copy", "fork", "fake", "v2", "classic", "old"}


class BuzzAnalyzer:
    """Buzz score — ticker and name signal quality for virality potential."""

    def score(self, sig: LaunchSignal) -> float:
        s = 50.0
        ticker = sig.ticker.upper()
        words  = set((sig.name + " " + sig.ticker).lower().split())

        # ticker length sweet spot
        if 3 <= len(ticker) <= 5:
            s += 15
        elif len(ticker) == 6:
            s += 5
        elif len(ticker) > 8:
            s -= 15

        # word signals
        if words & HYPE_WORDS:
            s += 15
        if words & DEGEN_WORDS:
            s += 10
        if words & DEAD_WORDS:
            s -= 30

        # all-caps ticker looks clean
        if ticker == ticker.upper() and ticker.isalpha():
            s += 5

        # name length — short punchy names win
        name_words = len(sig.name.split())
        if name_words <= 2:
            s += 5
        elif name_words >= 5:
            s -= 10

        return max(0.0, min(100.0, s))
