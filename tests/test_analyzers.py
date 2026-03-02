import pytest
from gyratt.models import LaunchSignal
from gyratt.analyzers.spread_analyzer import SpreadAnalyzer
from gyratt.analyzers.liquidity_analyzer import LiquidityAnalyzer
from gyratt.analyzers.buzz_analyzer import BuzzAnalyzer


def sig(**kw) -> LaunchSignal:
    d = dict(
        contract_address="AnalyzerCA", name="Gyratt Rat", ticker="GYRT",
        holder_count=250, lp_sol=12.0, lp_locked=True,
        age_minutes=25, volume_1h=40_000,
        buy_count_1h=60, sell_count_1h=20,
        top10_concentration=0.22, market_cap=400_000,
    )
    d.update(kw)
    return LaunchSignal(**d)


# === SpreadAnalyzer ===
class TestSpreadAnalyzer:
    def setup_method(self): self.a = SpreadAnalyzer()

    def test_returns_float(self):
        assert isinstance(self.a.score(sig()), float)

    def test_range(self):
        assert 0.0 <= self.a.score(sig()) <= 100.0

    def test_fast_growth_boosts(self):
        slow = self.a.score(sig(holder_count=10,  age_minutes=60))
        fast = self.a.score(sig(holder_count=300, age_minutes=20))
        assert fast > slow

    def test_high_holder_count_boosts(self):
        low  = self.a.score(sig(holder_count=5))
        high = self.a.score(sig(holder_count=800))
        assert high > low

    def test_low_concentration_boosts(self):
        low  = self.a.score(sig(top10_concentration=0.10))
        high = self.a.score(sig(top10_concentration=0.75))
        assert low > high

    def test_under_20_holders_penalized(self):
        v = self.a.score(sig(holder_count=5, age_minutes=30))
        assert v < 40

    def test_explosive_growth(self):
        v = self.a.score(sig(holder_count=500, age_minutes=20, top10_concentration=0.15))
        assert v >= 70

    def test_stagnant_growth_penalized(self):
        v = self.a.score(sig(holder_count=5, age_minutes=120))
        assert v < 40


# === LiquidityAnalyzer ===
class TestLiquidityAnalyzer:
    def setup_method(self): self.a = LiquidityAnalyzer()

    def test_returns_float(self):
        assert isinstance(self.a.score(sig()), float)

    def test_range(self):
        assert 0.0 <= self.a.score(sig()) <= 100.0

    def test_locked_boosts(self):
        locked   = self.a.score(sig(lp_locked=True))
        unlocked = self.a.score(sig(lp_locked=False))
        assert locked > unlocked

    def test_deep_lp_boosts(self):
        thin = self.a.score(sig(lp_sol=0.5))
        deep = self.a.score(sig(lp_sol=80))
        assert deep > thin

    def test_under_1sol_penalized(self):
        v = self.a.score(sig(lp_sol=0.3, lp_locked=False))
        assert v < 30

    def test_good_mc_lp_ratio(self):
        good = self.a.score(sig(lp_sol=50, market_cap=30_000))    # mc/lp ≈ 4
        bad  = self.a.score(sig(lp_sol=2,  market_cap=1_000_000)) # mc/lp = 3333
        assert good > bad

    def test_lp_flags_unlocked(self):
        flags = self.a.lp_flags(sig(lp_locked=False))
        assert any("LP" in f for f in flags)

    def test_lp_flags_thin(self):
        flags = self.a.lp_flags(sig(lp_sol=0.5))
        assert any("thin" in f.lower() or "2 SOL" in f for f in flags)

    def test_lp_flags_returns_list(self):
        assert isinstance(self.a.lp_flags(sig()), list)

    def test_lp_flags_clean_empty(self):
        flags = self.a.lp_flags(sig(lp_locked=True, lp_sol=50, market_cap=100_000))
        assert len(flags) == 0


# === BuzzAnalyzer ===
class TestBuzzAnalyzer:
    def setup_method(self): self.a = BuzzAnalyzer()

    def test_returns_float(self):
        assert isinstance(self.a.score(sig()), float)

    def test_range(self):
        assert 0.0 <= self.a.score(sig()) <= 100.0

    def test_short_ticker_boosts(self):
        short = self.a.score(sig(ticker="GEM"))
        long  = self.a.score(sig(ticker="TOOLONGTICKERXYZ"))
        assert short > long

    def test_hype_word_boosts(self):
        plain = self.a.score(sig(name="random",  ticker="RND"))
        hype  = self.a.score(sig(name="sol king", ticker="KING"))
        assert hype > plain

    def test_dead_word_penalized(self):
        clean = self.a.score(sig(name="Sol Rat", ticker="SRAT"))
        dead  = self.a.score(sig(name="safe inu", ticker="SAFEINU"))
        assert clean > dead

    def test_degen_words_boost(self):
        v = self.a.score(sig(name="based chad", ticker="CHAD"))
        assert v > 55

    def test_long_name_penalized(self):
        short = self.a.score(sig(name="Sol Rat"))
        long  = self.a.score(sig(name="this is a very long token name"))
        assert short >= long

    def test_clean_ticker_format(self):
        clean = self.a.score(sig(ticker="RAT"))
        assert clean >= 50
