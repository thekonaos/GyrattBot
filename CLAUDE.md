# GyrattBot — Project Context

## What is this

Solana pump.fun launch scanner and rotation engine. Scores new token launches in real-time through 5 metrics — spin_velocity, rat_spread, meta_lock, liquidity_grip, buzz_score — and issues a rotation verdict: HOT_SPIN / SPINNING / COOLING / DEAD_RAT.

## Stack

- **Python 3.10+** — core engine, agents, analyzers, scanner, 104 tests
- **TypeScript 5** — CLI scanner (`ts/cli.ts`)
- **Vue 3** — SpinCard dashboard (`dashboard/`)
- **FastAPI** — oracle (`gyratt/server.py`)
- **Docker** — compose for oracle + dashboard

## Architecture

```
LaunchSignal (input dataclass — age_minutes, buy/sell counts, lp_sol, etc.)
    ↓
GyrattEngine
  ├── SpinAgent             → spin_velocity   (weight 0.25)
  ├── SpreadAnalyzer        → rat_spread      (weight 0.25)
  ├── MetaAgent             → meta_lock       (weight 0.20)
  ├── LiquidityAnalyzer     → liquidity_grip  (weight 0.20)
  └── BuzzAnalyzer          → buzz_score      (weight 0.10)
    ↓
SpinReport (verdict, metrics, final_score, signals, spin_id)
```

## Key Files

| Path | Role |
|------|------|
| `gyratt/models.py` | `LaunchSignal`, `GyrattMetrics`, `SpinReport`, `GyrattVerdict` |
| `gyratt/engine.py` | `GyrattEngine.analyze()` |
| `gyratt/scanner.py` | `GyrattScanner` with dedup, filters, batch scan |
| `gyratt/agents/spin_agent.py` | Buy/sell pressure, volume-LP ratio, launch heat |
| `gyratt/agents/meta_agent.py` | META_CLUSTERS keyword matching + Claude Haiku fallback |
| `gyratt/analyzers/spread_analyzer.py` | Holder growth rate, concentration |
| `gyratt/analyzers/liquidity_analyzer.py` | LP lock, depth, MC/LP ratio |
| `gyratt/analyzers/buzz_analyzer.py` | Ticker length, name signal words |
| `gyratt/server.py` | FastAPI `POST /scan` |

## Key Rules

- All metrics normalized 0–100
- Verdict thresholds: HOT_SPIN≥75, SPINNING≥55, COOLING≥35, else DEAD_RAT
- `spin_id` = sha256(contract_address)[:8].upper()
- Claude Haiku in meta_agent; heuristic fallback if no API key
- `GyrattScanner` deduplicates by contract address — call `reset()` between sessions
- 70% coverage enforced by CI

## Testing

```bash
pytest tests/ -v
pytest tests/ --cov=gyratt --cov-fail-under=70
```

## Commit Style

```
feat(module): description
fix(module): fix
test(module): add tests
chore: maintenance

Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
```
