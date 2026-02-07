from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum


class GyrattVerdict(str, Enum):
    HOT_SPIN  = "HOT_SPIN"
    SPINNING  = "SPINNING"
    COOLING   = "COOLING"
    DEAD_RAT  = "DEAD_RAT"


@dataclass
class LaunchSignal:
    contract_address:    str
    name:                str
    ticker:              str
    holder_count:        int
    lp_sol:              float    # SOL in liquidity pool
    lp_locked:           bool
    age_minutes:         int      # minutes since launch
    volume_1h:           float    # USD volume last hour
    buy_count_1h:        int
    sell_count_1h:       int
    top10_concentration: float    # 0.0–1.0
    market_cap:          float    # USD


@dataclass
class GyrattMetrics:
    spin_velocity:  float   # launch momentum
    rat_spread:     float   # holder distribution quality
    meta_lock:      float   # meta alignment score
    liquidity_grip: float   # LP depth and lock
    buzz_score:     float   # ticker/name signal quality

    def final_score(self) -> float:
        return (
            self.spin_velocity  * 0.25 +
            self.rat_spread     * 0.25 +
            self.meta_lock      * 0.20 +
            self.liquidity_grip * 0.20 +
            self.buzz_score     * 0.10
        )


@dataclass
class SpinReport:
    spin_id:          str
    contract_address: str
    verdict:          GyrattVerdict
    metrics:          GyrattMetrics
    final_score:      float
    signals:          list[str] = field(default_factory=list)
    timestamp:        float = 0.0
