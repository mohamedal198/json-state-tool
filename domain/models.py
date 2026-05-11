"""
Domain Models.

Uses stdlib dataclasses with frozen=True to remain immutable — identical
semantics to Pydantic's ConfigDict(frozen=True).  When you install Pydantic
(pip install pydantic) the Pydantic version in domain/models_pydantic.py
is a drop-in replacement without touching any other layer.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class FileResult:
    """Result of analysing a single JSON file."""

    path: Path
    is_valid: bool
    size_bytes: int
    keys: tuple[str, ...]      # top-level keys found (empty when invalid)
    error: str | None = None

    def __post_init__(self) -> None:
        if self.size_bytes < 0:
            raise ValueError("size_bytes must be >= 0")


@dataclass(frozen=True)
class KeyDistribution:
    """How many times each top-level key appeared across all valid files."""

    counts: dict[str, int]

    @property
    def sorted_items(self) -> list[tuple[str, int]]:
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)


@dataclass(frozen=True)
class AnalysisReport:
    """Aggregate report produced by the analysis use-case."""

    total_files: int
    valid_files: int
    invalid_files: int
    average_size_bytes: float
    key_distribution: KeyDistribution
    results: tuple[FileResult, ...]

    @property
    def valid_pct(self) -> float:
        if self.total_files == 0:
            return 0.0
        return round(self.valid_files / self.total_files * 100, 1)

    @property
    def invalid_pct(self) -> float:
        if self.total_files == 0:
            return 0.0
        return round(self.invalid_files / self.total_files * 100, 1)

    @property
    def average_size_kb(self) -> float:
        return round(self.average_size_bytes / 1024, 2)

    @property
    def top_keys(self) -> list[tuple[str, int]]:
        return self.key_distribution.sorted_items[:20]

    def to_template_context(self) -> dict[str, Any]:
        """Flat dict ready to be unpacked into a Jinja2 template."""
        return {
            "total_files": self.total_files,
            "valid_files": self.valid_files,
            "invalid_files": self.invalid_files,
            "valid_pct": self.valid_pct,
            "invalid_pct": self.invalid_pct,
            "average_size_bytes": round(self.average_size_bytes, 2),
            "average_size_kb": self.average_size_kb,
            "top_keys": self.top_keys,
            "results": [
                {
                    "path": str(r.path),
                    "is_valid": r.is_valid,
                    "size_bytes": r.size_bytes,
                    "keys": list(r.keys),
                    "error": r.error,
                }
                for r in self.results
            ],
        }
