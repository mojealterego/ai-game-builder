"""Application ports used by engine adapters, independent of transport implementations."""
from __future__ import annotations

from typing import Any, Protocol


class UnityProjectPort(Protocol):
    """Domain-facing contract for inspecting and planning Unity project operations."""

    def inspect_project(self, root: str) -> dict[str, Any]:
        """Return a read-only inventory of a Unity project."""
        ...

    def plan_changes(self, root: str, operations: list[dict[str, Any]]) -> dict[str, Any]:
        """Validate a proposed change set without executing it."""
        ...
