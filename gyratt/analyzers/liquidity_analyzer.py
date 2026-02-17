from __future__ import annotations
from ..models import LaunchSignal

_SOL_USD = 150.0   # approximate, used for ratio calculations


class LiquidityAnalyzer:
    """Liquidity grip — LP depth, lock status, and market cap to LP ratio."""

    def score(self, sig: LaunchSignal) -> float:
        s = 40.0

        # LP lock is the biggest single signal
        if sig.lp_locked:
            s += 30
        else:
            s -= 20

        # LP depth in SOL
        if sig.lp_sol >= 50:
            s += 20
        elif sig.lp_sol >= 20:
            s += 12
        elif sig.lp_sol >= 5:
            s += 5
        elif sig.lp_sol < 1:
            s -= 20

        # market cap to LP ratio — lower = healthier backing
        lp_usd = sig.lp_sol * _SOL_USD
        if lp_usd > 0 and sig.market_cap > 0:
            mc_lp = sig.market_cap / lp_usd
            if mc_lp <= 5:
                s += 10   # well-backed
            elif mc_lp <= 15:
                s += 3
            elif mc_lp >= 50:
                s -= 15   # extremely thin relative to mcap

        return max(0.0, min(100.0, s))

    def lp_flags(self, sig: LaunchSignal) -> list[str]:
        flags: list[str] = []
        if not sig.lp_locked:
            flags.append("[WARN] LP not locked — rug risk")
        if sig.lp_sol < 2:
            flags.append("[WARN] LP below 2 SOL — thin liquidity")
        lp_usd = sig.lp_sol * _SOL_USD
        if lp_usd > 0 and sig.market_cap / lp_usd >= 50:
            flags.append("[WARN] MC/LP ratio extreme — overbought vs backing")
        return flags
