# ⚙ JSON State Tools

A professional CLI tool for analysing large collections of JSON files.  
Built with **Clean Architecture** (domain / infrastructure / interfaces separation).

---

## Architecture

```
json_state_tools/
├── domain/                  # Pure business logic — no I/O, no framework deps
│   ├── models.py            # Immutable dataclasses (FileResult, KeyDistribution, AnalysisReport)
│   ├── models_pydantic.py   # Drop-in Pydantic v2 version (activate after pip install pydantic)
│   └── analysis.py          # build_report() use-case
│
├── infrastructure/          # I/O concerns
│   ├── reader.py            # Async file reading (asyncio + thread-pool executor)
│   └── exporter.py          # Jinja2 HTML report generation
│
├── interfaces/              # Output rendering
│   └── renderer.py          # ANSI-coloured terminal output
│
├── templates/
│   └── report.html.j2       # Jinja2 HTML template (dark industrial theme)
│
└── main.py                  # CLI entry point (argparse)
```

---

## Quick start

```bash
# 1. Install dependencies
pip install jinja2 aiofiles pydantic rich typer

# 2. Run
python main.py /path/to/json/folder

# 3. With HTML export
python main.py /path/to/json/folder --export my_report.html

# 4. Non-recursive (top directory only)
python main.py /path/to/json/folder --no-recursive
```

---

## What it reports

| Metric | Description |
|---|---|
| **Total files** | Every `.json` file found |
| **Valid / Invalid** | Count + percentage of parseable vs broken files |
| **Average size** | Mean file size in bytes and KB |
| **Key distribution** | How many times each top-level key appeared across all valid files |
| **Error detail** | Per-file parse errors for every invalid file |

---

## Switching to Pydantic models

Once you have `pydantic>=2.7` installed, open `domain/__init__.py` and change:

```python
# from .models import ...
from .models_pydantic import AnalysisReport, FileResult, KeyDistribution
```

No other code needs to change — the interface is identical.

---

## Design decisions

- **Immutability**: every domain model uses `frozen=True` (dataclass) / `ConfigDict(frozen=True)` (Pydantic). Data flows in one direction; nothing mutates after construction.
- **Async I/O**: `asyncio.gather` + a semaphore cap of 512 lets the tool handle thousands of files without exhausting file descriptors or memory.
- **`to_template_context()`**: the `AnalysisReport` model carries its own serialisation method so the Jinja2 layer never needs to import domain internals.
- **Type hints everywhere**: every function parameter and return type is annotated for `mypy --strict` compatibility.
