"""
Pydantic-based domain models (drop-in replacement for models.py).

After installing Pydantic:
    pip install pydantic>=2.7

Replace the import in domain/__init__.py:
    from .models_pydantic import AnalysisReport, FileResult, KeyDistribution
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, field_validator


class FileResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    path: Path
    is_valid: bool
    size_bytes: int
    keys: tuple[str, ...]
    error: str | None = None

    @field_validator("size_bytes")
    @classmethod
    def size_must_be_non_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError("size_bytes must be >= 0")
        return v


class KeyDistribution(BaseModel):
    model_config = ConfigDict(frozen=True)

    counts: dict[str, int]

    @property
    def sorted_items(self) -> list[tuple[str, int]]:
        return sorted(self.counts.items(), key=lambda kv: kv[1], reverse=True)


class AnalysisReport(BaseModel):
    model_config = ConfigDict(frozen=True)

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
