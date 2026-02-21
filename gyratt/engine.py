from __future__ import annotations
import hashlib
import time
from .models import LaunchSignal, GyrattMetrics, SpinReport, GyrattVerdict
from .agents.spin_agent import SpinAgent
from .agents.meta_agent import MetaAgent
from .analyzers.spread_analyzer import SpreadAnalyzer
from .analyzers.liquidity_analyzer import LiquidityAnalyzer
from .analyzers.buzz_analyzer import BuzzAnalyzer


class GyrattEngine:
    """The Gyratt rotation engine — scans a LaunchSignal and issues a spin verdict."""

    def __init__(self, api_key: str | None = None) -> None:
        self._spin     = SpinAgent()
        self._meta     = MetaAgent(api_key)
        self._spread   = SpreadAnalyzer()
        self._liq      = LiquidityAnalyzer()
        self._buzz     = BuzzAnalyzer()

    # ------------------------------------------------------------------
    def analyze(self, sig: LaunchSignal) -> SpinReport:
        metrics = GyrattMetrics(
            spin_velocity  = self._spin.spin_velocity(sig),
            rat_spread     = self._spread.score(sig),
            meta_lock      = self._meta.meta_lock(sig),
            liquidity_grip = self._liq.score(sig),
            buzz_score     = self._buzz.score(sig),
        )
        score   = metrics.final_score()
        verdict = self._verdict(score)
        signals = self._build_signals(sig, metrics, verdict)

        return SpinReport(
            spin_id          = self._spin_id(sig.contract_address),
            contract_address = sig.contract_address,
            verdict          = verdict,
            metrics          = metrics,
            final_score      = round(score, 2),
            signals          = signals,
            timestamp        = time.time(),
        )

    # ------------------------------------------------------------------
    @staticmethod
    def _verdict(score: float) -> GyrattVerdict:
        if score >= 75: return GyrattVerdict.HOT_SPIN
        if score >= 55: return GyrattVerdict.SPINNING
        if score >= 35: return GyrattVerdict.COOLING
        return GyrattVerdict.DEAD_RAT

    @staticmethod
    def _spin_id(address: str) -> str:
        return hashlib.sha256(address.encode()).hexdigest()[:8].upper()

    def _build_signals(
        self,
        sig: LaunchSignal,
        metrics: GyrattMetrics,
        verdict: GyrattVerdict,
    ) -> list[str]:
        lines: list[str] = []
        lines.append(f"[GYRATT] Scan initiated — {self._spin_id(sig.contract_address)} ${sig.ticker}")

        # spin signals from agent
        for s in self._spin.spin_signals(sig):
            lines.append(s)

        # LP flags
        for f in self._liq.lp_flags(sig):
            lines.append(f)

        # meta clusters hit
        clusters = self._meta.matched_clusters(sig)
        if clusters:
            lines.append(f"[META] Aligned: {', '.join(clusters)}")

        # spread notes
        age = max(sig.age_minutes, 1)
        rate = sig.holder_count / age
        if rate >= 2.0:
            lines.append(f"[SPREAD] {rate:.1f} holders/min — organic growth")
        elif sig.holder_count < 20:
            lines.append("[SPREAD] Low holder count — unproven")

        lines.append(f"[VERDICT] {verdict.value} — {metrics.final_score():.1f}/100")
        return lines
