"""
The engine operating point a report is about, evaluated through the engine's view (the same path as the dashboard).
"""
from dataclasses import dataclass
from functools import cached_property
from typing import TYPE_CHECKING

from tools.reports.report import ReportError

if TYPE_CHECKING:
    from interface.gui.dashboard_view import EngineView, Snapshot


@dataclass
class Case:
    """The operating point a report is about: the engine, its input values and the evaluated point.
    `point` and `engine` are the dashboard's ready-to-draw data (interface/api/serialise.py), so the report paints
    exactly what the dashboard paints."""
    key: str
    view: "EngineView"
    values: dict
    snap: "Snapshot"

    @classmethod
    def evaluate(cls, key: str, view: "EngineView", values: dict) -> "Case":
        values = view.defaults | values
        try:
            snap = view.evaluate(values)
        except Exception as e:      # the model raising is a point it cannot run
            raise ReportError(f"The model could not run the design point: {e}") from None
        if snap.error:
            raise ReportError(f"The design point is not physical: {snap.error}")
        return cls(key, view, values, snap)

    @cached_property
    def point(self) -> dict:
        from interface.api.serialise import snapshot
        return snapshot(self.view, self.snap)

    @cached_property
    def engine(self) -> dict:
        from interface.api.serialise import engine_summary
        return engine_summary(self.key, self.key, self.view)
