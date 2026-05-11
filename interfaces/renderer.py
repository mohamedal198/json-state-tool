"""
Interfaces layer — ANSI-coloured terminal renderer.
Uses only stdlib; install rich + swap to renderer_rich.py for fancy output.
"""

from __future__ import annotations

from domain.models import AnalysisReport

# ANSI helpers
R  = "\033[0m"
B  = "\033[1m"
C  = "\033[96m"   # cyan
Y  = "\033[93m"   # yellow
G  = "\033[92m"   # green
RD = "\033[91m"   # red
M  = "\033[95m"   # magenta
DM = "\033[2m"    # dim


def _bar(pct: float, width: int = 25) -> str:
    filled = round(pct / 100 * width)
    return C + "█" * filled + DM + "░" * (width - filled) + R


def render_report(report: AnalysisReport) -> None:
    """Print the full analysis report to stdout."""
    w = 64
    line = "─" * w

    print()
    print(f"{C}{B}{'⚙  JSON State Tools — Analysis Report':^{w}}{R}")
    print(C + line + R)

    # Summary
    print(f"\n{B}  SUMMARY{R}")
    print(f"  {'Total files scanned':<30} {Y}{B}{report.total_files}{R}")
    print(
        f"  {'Valid JSON':<30} {G}{report.valid_files}{R}  "
        f"({report.valid_pct}%)  {_bar(report.valid_pct)}"
    )
    print(
        f"  {'Invalid JSON':<30} {RD}{report.invalid_files}{R}  "
        f"({report.invalid_pct}%)  {_bar(report.invalid_pct)}"
    )
    print(
        f"  {'Average file size':<30} "
        f"{Y}{report.average_size_bytes:,.1f}{R} bytes  "
        f"({report.average_size_kb} KB)"
    )

    # Key distribution
    if report.top_keys:
        print(f"\n{B}  TOP KEY DISTRIBUTION{R}")
        print(f"  {DM}{'Key':<28}{'Count':>8}   Bar{R}")
        print(f"  {line}")
        max_c = report.top_keys[0][1]
        for key, count in report.top_keys:
            bar = "▬" * round(count / max_c * 28) if max_c else ""
            print(f"  {M}{key:<28}{R}{C}{count:>8}{R}   {G}{bar}{R}")

    # Invalid detail
    bad = [r for r in report.results if not r.is_valid]
    if bad:
        print(f"\n{B}  INVALID FILES{R}")
        print(f"  {DM}{'File':<40}  Error{R}")
        print(f"  {line}")
        for r in bad[:50]:
            print(f"  {DM}{str(r.path):<40}{R}  {RD}{r.error}{R}")
        if len(bad) > 50:
            print(f"  … and {len(bad) - 50} more")

    print(f"\n{C}{line}{R}\n")
