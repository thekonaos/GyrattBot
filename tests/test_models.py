import pytest
from gyratt.models import LaunchSignal, GyrattMetrics, SpinReport, GyrattVerdict


def sig(**kw) -> LaunchSignal:
    d = dict(
        contract_address="TestCA123", name="Sol Rat", ticker="SRAT",
        holder_count=300, lp_sol=15.0, lp_locked=True,
        age_minutes=20, volume_1h=50_000,
        buy_count_1h=80, sell_count_1h=30,
        top10_concentration=0.25, market_cap=500_000,
    )
    d.update(kw)
    return LaunchSignal(**d)


def metrics(**kw) -> GyrattMetrics:
    d = dict(spin_velocity=70, rat_spread=65, meta_lock=60, liquidity_grip=70, buzz_score=55)
    d.update(kw)
    return GyrattMetrics(**d)


# LaunchSignal
def test_signal_creation():
    s = sig()
    assert s.contract_address == "TestCA123"
    assert s.ticker == "SRAT"

def test_signal_lp_locked_true():
    assert sig(lp_locked=True).lp_locked is True

def test_signal_lp_locked_false():
    assert sig(lp_locked=False).lp_locked is False

def test_signal_zero_volume():
    s = sig(volume_1h=0, buy_count_1h=0, sell_count_1h=0)
    assert s.volume_1h == 0

def test_signal_name_stored():
    assert sig(name="Giga Rat").name == "Giga Rat"

def test_signal_market_cap():
    assert sig(market_cap=1_000_000).market_cap == 1_000_000


# GyrattMetrics
def test_metrics_full_score():
    m = GyrattMetrics(spin_velocity=100, rat_spread=100, meta_lock=100,
                      liquidity_grip=100, buzz_score=100)
    assert m.final_score() == pytest.approx(100.0)

def test_metrics_zero_score():
    m = GyrattMetrics(spin_velocity=0, rat_spread=0, meta_lock=0,
                      liquidity_grip=0, buzz_score=0)
    assert m.final_score() == pytest.approx(0.0)

def test_metrics_weights_sum():
    assert 0.25 + 0.25 + 0.20 + 0.20 + 0.10 == pytest.approx(1.0)

def test_metrics_partial():
    m = GyrattMetrics(spin_velocity=80, rat_spread=60, meta_lock=70,
                      liquidity_grip=80, buzz_score=50)
    expected = 80*0.25 + 60*0.25 + 70*0.20 + 80*0.20 + 50*0.10
    assert m.final_score() == pytest.approx(expected)


# GyrattVerdict
def test_verdict_four_levels():
    assert len(GyrattVerdict) == 4

def test_verdict_hot_spin():
    assert GyrattVerdict.HOT_SPIN == "HOT_SPIN"

def test_verdict_spinning():
    assert GyrattVerdict.SPINNING == "SPINNING"

def test_verdict_cooling():
    assert GyrattVerdict.COOLING == "COOLING"

def test_verdict_dead_rat():
    assert GyrattVerdict.DEAD_RAT == "DEAD_RAT"


# SpinReport
def test_report_creation():
    r = SpinReport(
        spin_id="AA11BB22", contract_address="X", verdict=GyrattVerdict.HOT_SPIN,
        metrics=metrics(), final_score=80.0,
    )
    assert r.verdict == GyrattVerdict.HOT_SPIN
    assert r.final_score == 80.0

def test_report_signals_default():
    r = SpinReport(spin_id="X", contract_address="Y",
                   verdict=GyrattVerdict.COOLING, metrics=metrics(), final_score=40)
    assert r.signals == []

def test_report_with_signals():
    r = SpinReport(spin_id="X", contract_address="Y",
                   verdict=GyrattVerdict.SPINNING, metrics=metrics(), final_score=60,
                   signals=["[SPIN] hot launch"])
    assert len(r.signals) == 1
