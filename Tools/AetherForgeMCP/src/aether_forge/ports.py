"""Transport-independent application ports for engine adapters."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class UnityProjectPort:
    """Typed domain boundary for read-only Unity project operations."""

    inspect_project: Callable[[str], dict[str, Any]]
    plan_changes: Callable[[str, list[dict[str, Any]]], dict[str, Any]]
