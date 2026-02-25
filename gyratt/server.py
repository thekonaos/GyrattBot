from __future__ import annotations
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from .models import LaunchSignal
from .engine import GyrattEngine

app = FastAPI(title="GyrattBot Oracle", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

_engine = GyrattEngine()


class SignalRequest(BaseModel):
    contract_address:    str
    name:                str
    ticker:              str
    holder_count:        int
    lp_sol:              float
    lp_locked:           bool
    age_minutes:         int
    volume_1h:           float
    buy_count_1h:        int
    sell_count_1h:       int
    top10_concentration: float
    market_cap:          float


@app.get("/")
def root():
    return {"service": "gyrattbot-oracle", "version": "0.1.0"}


@app.get("/health")
def health():
    return {"status": "spinning"}


@app.post("/scan")
def scan(req: SignalRequest):
    sig = LaunchSignal(**req.model_dump())
    r = _engine.analyze(sig)
    return {
        "spin_id":          r.spin_id,
        "contract_address": r.contract_address,
        "verdict":          r.verdict.value,
        "final_score":      r.final_score,
        "metrics": {
            "spin_velocity":  r.metrics.spin_velocity,
            "rat_spread":     r.metrics.rat_spread,
            "meta_lock":      r.metrics.meta_lock,
            "liquidity_grip": r.metrics.liquidity_grip,
            "buzz_score":     r.metrics.buzz_score,
        },
        "signals":   r.signals,
        "timestamp": r.timestamp,
    }
