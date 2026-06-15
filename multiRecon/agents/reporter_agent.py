from __future__ import annotations

from pathlib import Path

from multiRecon.agents.base import BaseAgent
from multiRecon.reports.generator import ReportGenerator
from multiRecon.state import MissionState


class ReporterAgent(BaseAgent):
    name = "reporter"

    def __init__(self, *, output_dir: Path, **kwargs) -> None:
        super().__init__(**kwargs)
        self.output_dir = output_dir

    async def run(self, state: MissionState) -> MissionState:
        if self.name not in state["completed_agents"]:
            state["completed_agents"].append(self.name)
        state["current_phase"] = "completed"
        generator = ReportGenerator(output_dir=self.output_dir)
        paths = await generator.generate(state, formats=state["output_formats"])
        state["report_paths"] = {name: str(path) for name, path in paths.items()}
        return state
