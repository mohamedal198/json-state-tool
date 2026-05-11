"""
Infrastructure layer — async I/O for reading JSON files at scale.
Uses asyncio + stdlib (no aiofiles needed); for even higher throughput
swap the open() calls for aiofiles.open() after pip install aiofiles.
"""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

from domain.models import FileResult

_SEMAPHORE_LIMIT = 512


async def _read_single(path: Path, sem: asyncio.Semaphore) -> FileResult:
    """Read and validate one JSON file, returning a FileResult."""
    async with sem:
        loop = asyncio.get_running_loop()
        try:
            size_bytes: int = os.path.getsize(path)
            # Offload blocking I/O to a thread-pool so the event loop stays free
            raw: str = await loop.run_in_executor(
                None, path.read_text, "utf-8"
            )
            data = json.loads(raw)
            keys: tuple[str, ...] = ()
            if isinstance(data, dict):
                keys = tuple(data.keys())
            return FileResult(
                path=path,
                is_valid=True,
                size_bytes=size_bytes,
                keys=keys,
            )
        except json.JSONDecodeError as exc:
            return FileResult(
                path=path,
                is_valid=False,
                size_bytes=os.path.getsize(path) if path.exists() else 0,
                keys=(),
                error=f"JSONDecodeError: {exc.msg} (line {exc.lineno})",
            )
        except OSError as exc:
            return FileResult(
                path=path,
                is_valid=False,
                size_bytes=0,
                keys=(),
                error=f"OSError: {exc.strerror}",
            )


async def read_all(paths: list[Path]) -> list[FileResult]:
    """
    Concurrently read all *paths* and return one FileResult per file.
    Safe for thousands of files thanks to the semaphore.
    """
    sem = asyncio.Semaphore(_SEMAPHORE_LIMIT)
    tasks = [_read_single(p, sem) for p in paths]
    return list(await asyncio.gather(*tasks))


def collect_json_paths(root: Path, recursive: bool = True) -> list[Path]:
    """Return all *.json files under *root* (optionally recursive)."""
    pattern = "**/*.json" if recursive else "*.json"
    return sorted(root.glob(pattern))
