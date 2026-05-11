"""
Use-case: analyse a collection of FileResult objects into an AnalysisReport.
Pure domain logic — no I/O, no framework dependencies.
"""

from __future__ import annotations

from collections import Counter

from .models import AnalysisReport, FileResult, KeyDistribution


def build_report(results: list[FileResult]) -> AnalysisReport:
    """Aggregate a list of FileResult objects into an AnalysisReport."""

    total = len(results)
    valid = [r for r in results if r.is_valid]
    invalid = [r for r in results if not r.is_valid]

    avg_size = sum(r.size_bytes for r in results) / total if total else 0.0

    key_counter: Counter[str] = Counter()
    for r in valid:
        key_counter.update(r.keys)

    return AnalysisReport(
        total_files=total,
        valid_files=len(valid),
        invalid_files=len(invalid),
        average_size_bytes=avg_size,
        key_distribution=KeyDistribution(counts=dict(key_counter)),
        results=tuple(results),
    )
