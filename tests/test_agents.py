import pytest
from gyratt.models import LaunchSignal
from gyratt.agents.spin_agent import SpinAgent
from gyratt.agents.meta_agent import MetaAgent


def sig(**kw) -> LaunchSignal:
    d = dict(
        contract_address="AgentCA", name="Sol Rat", ticker="SRAT",
        holder_count=300, lp_sol=15.0, lp_locked=True,
        age_minutes=20, volume_1h=50_000,
        buy_count_1h=80, sell_count_1h=20,
        top10_concentration=0.22, market_cap=500_000,
    )
    d.update(kw)
    return LaunchSignal(**d)


# === SpinAgent ===
class TestSpinAgent:
    def setup_method(self): self.a = SpinAgent()

    def test_returns_float(self):
        assert isinstance(self.a.spin_velocity(sig()), float)

    def test_range(self):
        assert 0.0 <= self.a.spin_velocity(sig()) <= 100.0

    def test_heavy_buys_boost(self):
        low  = self.a.spin_velocity(sig(buy_count_1h=10, sell_count_1h=90))
        high = self.a.spin_velocity(sig(buy_count_1h=90, sell_count_1h=10))
        assert high > low

    def test_high_vol_lp_ratio_boosts(self):
        low  = self.a.spin_velocity(sig(volume_1h=100,    lp_sol=50))
        high = self.a.spin_velocity(sig(volume_1h=500_000, lp_sol=5))
        assert high > low

    def test_hot_launch_bonus(self):
        slow = self.a.spin_velocity(sig(age_minutes=5,  buy_count_1h=5))
        hot  = self.a.spin_velocity(sig(age_minutes=10, buy_count_1h=80))
        assert hot > slow

    def test_dead_after_2h(self):
        old = self.a.spin_velocity(sig(age_minutes=150, buy_count_1h=3, sell_count_1h=50))
        new = self.a.spin_velocity(sig(age_minutes=10,  buy_count_1h=3, sell_count_1h=50))
        assert new > old

    def test_zero_buys(self):
        v = self.a.spin_velocity(sig(buy_count_1h=0, sell_count_1h=100))
        assert v <= 40

    def test_spin_signals_strong_buy(self):
        signals = self.a.spin_signals(sig(buy_count_1h=90, sell_count_1h=10))
        assert any("SPIN" in s for s in signals)

    def test_spin_signals_hot_launch(self):
        signals = self.a.spin_signals(sig(age_minutes=10, buy_count_1h=60))
        assert any("Hot launch" in s or "hot" in s.lower() for s in signals)

    def test_spin_signals_sell_warn(self):
        signals = self.a.spin_signals(sig(buy_count_1h=10, sell_count_1h=90))
        assert any("WARN" in s for s in signals)

    def test_spin_signals_returns_list(self):
        assert isinstance(self.a.spin_signals(sig()), list)


# === MetaAgent ===
class TestMetaAgent:
    def setup_method(self): self.a = MetaAgent(api_key=None)

    def test_returns_float(self):
        assert isinstance(self.a.meta_lock(sig()), float)

    def test_range(self):
        assert 0.0 <= self.a.meta_lock(sig()) <= 100.0

    def test_ai_meta_boosts(self):
        normal = self.a.meta_lock(sig(name="random coin", ticker="RND"))
        ai     = self.a.meta_lock(sig(name="ai agent bot", ticker="AGI"))
        assert ai > normal

    def test_noise_word_reduces(self):
        clean = self.a.meta_lock(sig(name="Sol Rat",  ticker="SRAT"))
        noisy = self.a.meta_lock(sig(name="safe inu", ticker="SAFEINU"))
        assert clean > noisy

    def test_ticker_length_sweet_spot(self):
        short  = self.a.meta_lock(sig(ticker="GEM"))
        long   = self.a.meta_lock(sig(ticker="TOOLONGNAME"))
        assert short >= long

    def test_culture_meta_boosts(self):
        v = self.a.meta_lock(sig(name="based sigma", ticker="CHAD"))
        assert v > 40

    def test_multi_cluster_hit(self):
        single = self.a.meta_lock(sig(name="sol coin", ticker="SOL"))
        multi  = self.a.meta_lock(sig(name="sol ai god", ticker="SAIG"))
        assert multi > single

    def test_matched_clusters_returns_list(self):
        assert isinstance(self.a.matched_clusters(sig()), list)

    def test_matched_clusters_ai(self):
        clusters = self.a.matched_clusters(sig(name="ai agent", ticker="AGT"))
        assert "ai" in clusters

    def test_matched_clusters_none(self):
        clusters = self.a.matched_clusters(sig(name="xyz", ticker="XYZ"))
        assert isinstance(clusters, list)
