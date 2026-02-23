from __future__ import annotations
import time
from dataclasses import dataclass
from .models import LaunchSignal, SpinReport
from .engine import GyrattEngine


@dataclass
class ScanConfig:
    min_score:       float = 55.0    # only emit reports above this score
    min_lp_sol:      float = 2.0
    max_age_minutes: int   = 60
    poll_interval:   float = 10.0    # seconds between scans


class GyrattScanner:
    """Polling scanner — feeds LaunchSignals into the engine and filters results."""

    def __init__(self, config: ScanConfig | None = None, api_key: str | None = None) -> None:
        self.config = config or ScanConfig()
        self._engine = GyrattEngine(api_key)
        self._seen: set[str] = set()

    def scan_one(self, sig: LaunchSignal) -> SpinReport | None:
        if sig.contract_address in self._seen:
            return None
        if sig.lp_sol < self.config.min_lp_sol:
            return None
        if sig.age_minutes > self.config.max_age_minutes:
            return None

        report = self._engine.analyze(sig)
        self._seen.add(sig.contract_address)

        if report.final_score >= self.config.min_score:
            return report
        return None

    def scan_batch(self, signals: list[LaunchSignal]) -> list[SpinReport]:
        results: list[SpinReport] = []
        for sig in signals:
            r = self.scan_one(sig)
            if r:
                results.append(r)
        results.sort(key=lambda r: r.final_score, reverse=True)
        return results

    def reset(self) -> None:
        self._seen.clear()
