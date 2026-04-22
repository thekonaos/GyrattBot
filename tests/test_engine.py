import pytest
from gyratt.models import LaunchSignal, GyrattVerdict
from gyratt.engine import GyrattEngine


def sig(**kw) -> LaunchSignal:
    d = dict(
        contract_address="EngineCA01", name="Giga Rat", ticker="GRAT",
        holder_count=350, lp_sol=20.0, lp_locked=True,
        age_minutes=15, volume_1h=80_000,
        buy_count_1h=100, sell_count_1h=25,
        top10_concentration=0.20, market_cap=600_000,
    )
    d.update(kw)
    return LaunchSignal(**d)


@pytest.fixture
def engine():
    return GyrattEngine(api_key=None)


def test_analyze_returns_report(engine):
    assert engine.analyze(sig()) is not None

def test_report_verdict_type(engine):
    assert isinstance(engine.analyze(sig()).verdict, GyrattVerdict)

def test_report_spin_id_8chars(engine):
    assert len(engine.analyze(sig()).spin_id) == 8

def test_report_spin_id_uppercase(engine):
    r = engine.analyze(sig())
    assert r.spin_id == r.spin_id.upper()

def test_report_score_range(engine):
    r = engine.analyze(sig())
    assert 0.0 <= r.final_score <= 100.0

def test_report_signals_not_empty(engine):
    assert len(engine.analyze(sig()).signals) > 0

def test_report_signals_has_verdict(engine):
    r = engine.analyze(sig())
    assert any("VERDICT" in l for l in r.signals)

def test_report_contract_preserved(engine):
    r = engine.analyze(sig(contract_address="UNIQUECA999"))
    assert r.contract_address == "UNIQUECA999"

def test_report_timestamp_set(engine):
    import time
    before = time.time()
    r = engine.analyze(sig())
    assert r.timestamp >= before

def test_dead_rat_for_trash(engine):
    r = engine.analyze(sig(
        lp_locked=False, lp_sol=0.2, holder_count=5,
        buy_count_1h=0, sell_count_1h=100, volume_1h=0,
        top10_concentration=0.90, market_cap=1000,
        age_minutes=180, name="safe inu", ticker="SAFEINU",
    ))
    assert r.verdict in (GyrattVerdict.DEAD_RAT, GyrattVerdict.COOLING)

def test_hot_spin_for_gem(engine):
    r = engine.analyze(sig(
        lp_locked=True, lp_sol=50, holder_count=800,
        buy_count_1h=200, sell_count_1h=20, volume_1h=500_000,
        top10_concentration=0.12, market_cap=200_000,
        age_minutes=10, name="ai god", ticker="AGOD",
    ))
    assert r.verdict in (GyrattVerdict.HOT_SPIN, GyrattVerdict.SPINNING)

def test_different_contracts_different_ids(engine):
    r1 = engine.analyze(sig(contract_address="AAA"))
    r2 = engine.analyze(sig(contract_address="BBB"))
    assert r1.spin_id != r2.spin_id

def test_metrics_all_in_range(engine):
    m = engine.analyze(sig()).metrics
    for v in [m.spin_velocity, m.rat_spread, m.meta_lock, m.liquidity_grip, m.buzz_score]:
        assert 0.0 <= v <= 100.0

def test_lp_warn_in_signals_for_unlocked(engine):
    r = engine.analyze(sig(lp_locked=False))
    assert any("WARN" in l for l in r.signals)

def test_meta_aligned_in_signals(engine):
    r = engine.analyze(sig(name="ai agent bot", ticker="AIB"))
    assert any("META" in l for l in r.signals)
