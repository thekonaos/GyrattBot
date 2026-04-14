# Contributing to GyrattBot

## Setup

```bash
git clone https://github.com/gyrattbotdev/gyratt-bot
cd gyratt-bot
pip install -e ".[dev]"
pytest tests/ -v
```

All 104 tests should pass.

## Branch Workflow

```bash
git checkout -b feature/your-feature
pytest tests/ -v
git commit -m "feat(module): description"
git push origin feature/your-feature
```

## What to Work On

- **New meta clusters** — add keyword sets to `META_CLUSTERS` in `meta_agent.py`
- **Scanner filters** — extend `ScanConfig` fields in `scanner.py`
- **New analyzers** — add to `gyratt/analyzers/`, register in `engine.py`
- **CLI flags** — extend `ts/cli.ts`
- **Dashboard** — add Vue components in `dashboard/src/`

## Code Standards

- Python: dataclasses only, no Pydantic in core
- All metrics normalized 0–100
- New agents: `analyze(sig: LaunchSignal) -> float`
- New analyzers: `score(sig: LaunchSignal) -> float`
- 70%+ coverage required (CI enforces)

## Commit Style

```
feat(scanner): add min_holder filter to ScanConfig
fix(meta_agent): handle single-word token names
test(spread_analyzer): add concentration boundary tests
chore: bump deps
```

## Pull Request Checklist

- [ ] All tests pass
- [ ] New code has coverage
- [ ] Metrics output 0–100
- [ ] No external ML deps introduced
