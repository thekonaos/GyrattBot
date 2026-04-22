import pytest
from gyratt.engine import GyrattEngine
from gyratt.models import GyrattVerdict
from gyratt.scanner import GyrattScanner, ScanConfig
from gyratt.models import LaunchSignal


def sig(**kw) -> LaunchSignal:
    d = dict(
        contract_address="HelpCA01", name="Spin Rat", ticker="SPIN",
        holder_count=200, lp_sol=10.0, lp_locked=True,
        age_minutes=20, volume_1h=30_000,
        buy_count_1h=50, sell_count_1h=15,
        top10_concentration=0.25, market_cap=300_000,
    )
    d.update(kw)
    return LaunchSignal(**d)


# --- verdict thresholds ---
def test_verdict_hot_spin():     assert GyrattEngine._verdict(80) == GyrattVerdict.HOT_SPIN
def test_verdict_spinning():     assert GyrattEngine._verdict(65) == GyrattVerdict.SPINNING
def test_verdict_cooling():      assert GyrattEngine._verdict(45) == GyrattVerdict.COOLING
def test_verdict_dead_rat():     assert GyrattEngine._verdict(20) == GyrattVerdict.DEAD_RAT
def test_verdict_boundary_75():  assert GyrattEngine._verdict(75) == GyrattVerdict.HOT_SPIN
def test_verdict_boundary_74():  assert GyrattEngine._verdict(74) == GyrattVerdict.SPINNING
def test_verdict_boundary_55():  assert GyrattEngine._verdict(55) == GyrattVerdict.SPINNING
def test_verdict_boundary_54():  assert GyrattEngine._verdict(54) == GyrattVerdict.COOLING
def test_verdict_boundary_35():  assert GyrattEngine._verdict(35) == GyrattVerdict.COOLING
def test_verdict_boundary_34():  assert GyrattEngine._verdict(34) == GyrattVerdict.DEAD_RAT
def test_verdict_zero():         assert GyrattEngine._verdict(0)  == GyrattVerdict.DEAD_RAT
def test_verdict_100():          assert GyrattEngine._verdict(100) == GyrattVerdict.HOT_SPIN

# --- spin_id ---
def test_spin_id_length():        assert len(GyrattEngine._spin_id("X")) == 8
def test_spin_id_uppercase():     assert GyrattEngine._spin_id("x") == GyrattEngine._spin_id("x").upper()
def test_spin_id_deterministic(): assert GyrattEngine._spin_id("abc") == GyrattEngine._spin_id("abc")
def test_spin_id_unique():        assert GyrattEngine._spin_id("AAA") != GyrattEngine._spin_id("BBB")


# --- GyrattScanner ---
class TestGyrattScanner:
    def setup_method(self):
        self.scanner = GyrattScanner(ScanConfig(min_score=0, min_lp_sol=1, max_age_minutes=120))

    def test_scan_one_returns_report(self):
        assert self.scanner.scan_one(sig()) is not None

    def test_scan_one_deduplicates(self):
        self.scanner.scan_one(sig(contract_address="DUPETEST"))
        result = self.scanner.scan_one(sig(contract_address="DUPETEST"))
        assert result is None

    def test_scan_one_filters_thin_lp(self):
        scanner = GyrattScanner(ScanConfig(min_lp_sol=5.0, min_score=0))
        result = scanner.scan_one(sig(lp_sol=0.5))
        assert result is None

    def test_scan_one_filters_old(self):
        scanner = GyrattScanner(ScanConfig(max_age_minutes=30, min_score=0, min_lp_sol=1))
        result = scanner.scan_one(sig(age_minutes=90))
        assert result is None

    def test_scan_batch_returns_list(self):
        result = self.scanner.scan_batch([sig(contract_address="A"), sig(contract_address="B")])
        assert isinstance(result, list)

    def test_scan_batch_sorted_by_score(self):
        results = self.scanner.scan_batch([
            sig(contract_address="LOW", buy_count_1h=5, sell_count_1h=95),
            sig(contract_address="HIGH", buy_count_1h=95, sell_count_1h=5, lp_sol=50),
        ])
        if len(results) >= 2:
            assert results[0].final_score >= results[1].final_score

    def test_scanner_reset_clears_seen(self):
        self.scanner.scan_one(sig(contract_address="RESETTEST"))
        self.scanner.reset()
        result = self.scanner.scan_one(sig(contract_address="RESETTEST"))
        assert result is not None

    def test_min_score_filter(self):
        scanner = GyrattScanner(ScanConfig(min_score=99, min_lp_sol=1, max_age_minutes=120))
        result = scanner.scan_one(sig(
            buy_count_1h=0, sell_count_1h=100, lp_locked=False,
            volume_1h=0, holder_count=1,
        ))
        assert result is None
