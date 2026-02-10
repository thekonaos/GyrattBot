from __future__ import annotations
from ..models import LaunchSignal


class SpinAgent:
    """Measures launch momentum — how fast and clean the token is gaining traction."""

    def spin_velocity(self, sig: LaunchSignal) -> float:
        s = 40.0

        # buy/sell pressure ratio
        total_txs = sig.buy_count_1h + sig.sell_count_1h
        if total_txs > 0:
            buy_ratio = sig.buy_count_1h / total_txs
            if buy_ratio >= 0.75:
                s += 25
            elif buy_ratio >= 0.60:
                s += 15
            elif buy_ratio >= 0.50:
                s += 5
            elif buy_ratio < 0.35:
                s -= 20

        # volume relative to LP (volume/lp ratio shows real demand)
        if sig.lp_sol > 0:
            vol_lp = sig.volume_1h / (sig.lp_sol * 150)  # ~150 USD/SOL
            if vol_lp >= 3.0:
                s += 20
            elif vol_lp >= 1.0:
                s += 10
            elif vol_lp >= 0.3:
                s += 3
            elif vol_lp < 0.05:
                s -= 15

        # age factor — early velocity matters more in first 30 min
        if sig.age_minutes <= 15 and sig.buy_count_1h >= 50:
            s += 15   # hot launch
        elif sig.age_minutes <= 30 and sig.buy_count_1h >= 30:
            s += 8
        elif sig.age_minutes > 120 and sig.buy_count_1h < 10:
            s -= 15   # dead after 2h

        return max(0.0, min(100.0, s))

    def spin_signals(self, sig: LaunchSignal) -> list[str]:
        signals: list[str] = []
        total = sig.buy_count_1h + sig.sell_count_1h
        if total > 0 and sig.buy_count_1h / total >= 0.70:
            signals.append(f"[SPIN] Strong buy pressure — {sig.buy_count_1h}B / {sig.sell_count_1h}S")
        if sig.age_minutes <= 15 and sig.buy_count_1h >= 50:
            signals.append("[SPIN] Hot launch — >50 buys in first 15 min")
        if total > 0 and sig.sell_count_1h / total >= 0.65:
            signals.append("[WARN] Sell pressure dominant — rotation slowing")
        return signals
