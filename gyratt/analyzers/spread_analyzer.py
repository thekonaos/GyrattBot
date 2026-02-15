from __future__ import annotations
from ..models import LaunchSignal


class SpreadAnalyzer:
    """Rat spread — holder distribution quality relative to token age."""

    def score(self, sig: LaunchSignal) -> float:
        s = 40.0

        # organic growth rate: holders per minute since launch
        age = max(sig.age_minutes, 1)
        growth_rate = sig.holder_count / age

        if growth_rate >= 5.0:
            s += 25   # explosive organic spread
        elif growth_rate >= 2.0:
            s += 15
        elif growth_rate >= 0.5:
            s += 5
        elif growth_rate < 0.1:
            s -= 15   # stagnant holder growth

        # absolute holder count health
        if sig.holder_count >= 500:
            s += 20
        elif sig.holder_count >= 200:
            s += 10
        elif sig.holder_count >= 50:
            s += 3
        elif sig.holder_count < 20:
            s -= 20

        # concentration check
        if sig.top10_concentration <= 0.20:
            s += 15
        elif sig.top10_concentration <= 0.35:
            s += 5
        elif sig.top10_concentration >= 0.60:
            s -= 20
        elif sig.top10_concentration >= 0.50:
            s -= 10

        return max(0.0, min(100.0, s))
