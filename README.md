<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=16a34a&height=200&section=header&text=GyrattBot&fontSize=72&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Solana%20Launch%20Scanner%20%26%20Rotation%20Engine&descAlignY=60&descColor=86efac" />

[![Python](https://img.shields.io/badge/Python-3.10%2B-16a34a?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-4ade80?style=flat-square&logo=typescript&logoColor=white)](https://typescriptlang.org)
[![Vue](https://img.shields.io/badge/Vue-3.x-86efac?style=flat-square&logo=vuedotjs&logoColor=white)](https://vuejs.org)
[![Tests](https://img.shields.io/badge/tests-104%20passing-16a34a?style=flat-square)](tests/)
[![License](https://img.shields.io/badge/license-MIT-4ade80?style=flat-square)](LICENSE)
[![Docker](https://img.shields.io/badge/docker-ready-15803d?style=flat-square&logo=docker&logoColor=white)](Dockerfile)

</div>

---

A rat never stops spinning. It doesn't wait for confirmation. It doesn't read the whitepaper. It reads the floor — who's buying, how fast the holders are spreading, whether the liquidity is actually locked, whether the name and ticker match anything real people are chasing right now.

**GyrattBot** is a Solana pump.fun launch scanner built on the same instinct. Every new token is a rotation signal. Some are HOT_SPIN — explosive buy pressure, clean LP, organic holder growth, meta-aligned ticker. Most are DEAD_RAT — thin liquidity, no momentum, noise keywords, 10 wallets holding 80%.

GyrattBot reads the signal in real time and tells you which one you're looking at before you've even opened the chart.

---

## How It Works

Each token launch is ingested as a `LaunchSignal` and run through a five-layer rotation engine:

```
LaunchSignal (address, ticker, holders, lp_sol, age_minutes, buy/sell counts, ...)
    ↓
GyrattEngine
  ├── SpinAgent          → spin_velocity   (0–100)
  ├── MetaAgent          → meta_lock       (0–100)
  ├── SpreadAnalyzer     → rat_spread      (0–100)
  ├── LiquidityAnalyzer  → liquidity_grip  (0–100)
  └── BuzzAnalyzer       → buzz_score      (0–100)
    ↓
SpinReport
  { verdict, metrics, final_score, signals, spin_id }
```

Weighted composite score:

| Metric | Weight | What It Reads |
|---|---|---|
| Spin Velocity | 25% | Buy/sell ratio, volume-to-LP pressure, launch heat |
| Rat Spread | 25% | Holder growth rate, distribution quality |
| Meta Lock | 20% | Alignment with current Solana trending clusters |
| Liquidity Grip | 20% | LP depth, lock status, MC/LP ratio |
| Buzz Score | 10% | Ticker length, name virality, signal vs noise words |

---

## Verdicts

| Verdict | Score | Action |
|---|---|---|
| `HOT_SPIN` | 75–100 | Full rotation territory. All signals green. |
| `SPINNING` | 55–74 | Showing heat. Watch the next 15 min. |
| `COOLING` | 35–54 | Momentum fading. Risk increasing. |
| `DEAD_RAT` | 0–34 | No rotation. Skip. |

---

## Install

```bash
pip install gyrattbot
```

Or from source:

```bash
git clone https://github.com/gyrattbotdev/gyratt-bot
cd gyratt-bot
pip install -e ".[dev]"
```

---

## Python API

```python
from gyratt.models import LaunchSignal
from gyratt.engine import GyrattEngine

signal = LaunchSignal(
    contract_address="7xKX...",
    name="Giga Rat",
    ticker="GRAT",
    holder_count=350,
    lp_sol=18.0,
    lp_locked=True,
    age_minutes=12,
    volume_1h=95_000,
    buy_count_1h=110,
    sell_count_1h=28,
    top10_concentration=0.20,
    market_cap=480_000,
)

engine = GyrattEngine()
report = engine.analyze(signal)

print(report.verdict)       # HOT_SPIN
print(report.final_score)   # 78.3
for line in report.signals:
    print(line)
```

---

## Scanner

```python
from gyratt.scanner import GyrattScanner, ScanConfig

scanner = GyrattScanner(ScanConfig(min_score=55, min_lp_sol=3, max_age_minutes=60))

# feed a batch of new launches
results = scanner.scan_batch(signals)
for r in results:
    print(f"{r.verdict} {r.final_score:.1f} — {r.contract_address}")
```

---

## CLI

```bash
cd ts && npm install
npx ts-node cli.ts \
  --address 7xKX... --name "Giga Rat" --ticker GRAT \
  --holders 350 --lp 18 --locked --age 12 \
  --vol 95000 --buys 110 --sells 28 \
  --top10 0.20 --mcap 480000
```

---

## Dashboard

```bash
docker compose up
```

- Oracle: `http://localhost:8000`
- Dashboard: `http://localhost:5173`

POST to `/scan`:

```json
{
  "contract_address": "7xKX...",
  "name": "Giga Rat",
  "ticker": "GRAT",
  "holder_count": 350,
  "lp_sol": 18.0,
  "lp_locked": true,
  "age_minutes": 12,
  "volume_1h": 95000,
  "buy_count_1h": 110,
  "sell_count_1h": 28,
  "top10_concentration": 0.20,
  "market_cap": 480000
}
```

---

## Tests

```bash
pytest tests/ -v
```

104 tests. All passing.

---

## Stack

- **Python 3.10+** — rotation engine, scanner, agents, analyzers
- **TypeScript 5** — CLI scanner
- **Vue 3** — live SpinCard dashboard
- **FastAPI** — REST oracle
- **Docker** — one-command spin-up
- **GitHub Actions** — CI on Python 3.10, 3.11, 3.12

---

<div align="center">
<img src="https://capsule-render.vercel.app/api?type=waving&color=16a34a&height=100&section=footer" />
</div>
