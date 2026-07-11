# Free Model Coding Eval

A systematic, reproducible benchmark of free-tier LLM coding assistants available through OpenCode.

## Quick Start

```bash
cd ~/projects/free-model-eval
python3 scripts/run_eval.py    # Generate solutions (~2h)
python3 scripts/grade.py       # Grade solutions (~1h)
python3 scripts/report.py      # Generate rankings (~1m)
```

## Models Tested

| Model | Context | Cost |
|-------|---------|------|
| Big Pickle | 200K | $0 |
| DeepSeek V4 Flash Free | 200K | $0 |
| Hy3 Free | 190K | $0 |
| MiMo V2.5 Free | 200K | $0 |
| Nemotron 3 Ultra Free | 1M | $0 |
| North Mini Code Free | 256K | $0 |

## Documentation

See [docs/](docs/) for:
- [Methodology](docs/methodology.md)
- [Current Status](docs/status.md)
- [Commands](docs/commands.md)
- [Gotchas](docs/gotchas.md)
- [Architecture](docs/architecture.md)
- [Preliminary Results](docs/results-preliminary.md)
- [Paper Outline](docs/paper/outline.md)
