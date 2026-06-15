from __future__ import annotations

import copy
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from multiRecon.reports.pdf import write_text_pdf
from multiRecon.state import MissionState, utc_now


class ReportGenerator:
    def __init__(self, *, output_dir: Path) -> None:
        self.output_dir = output_dir
        self.templates_dir = Path(__file__).parent / "templates"

    async def generate(self, state: MissionState, *, formats: list[str]) -> dict[str, Path]:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        stem = self._build_stem(state["target"], generated_at)
        paths = {
            report_format: self.output_dir / f"{stem}.{report_format}"
            for report_format in formats
        }
        snapshot = copy.deepcopy(state)
        snapshot.setdefault("ended_at", utc_now())
        snapshot["current_phase"] = "completed"
        snapshot["report_paths"] = {
            report_format: str(path.resolve())
            for report_format, path in paths.items()
        }
        markdown = self.render_markdown(snapshot, generated_at=generated_at)

        if "md" in formats:
            path = paths["md"]
            path.write_text(markdown, encoding="utf-8")

        if "json" in formats:
            path = paths["json"]
            path.write_text(json.dumps(snapshot, indent=2, sort_keys=True), encoding="utf-8")

        if "pdf" in formats:
            path = paths["pdf"]
            html = self.render_html(snapshot, markdown=markdown, generated_at=generated_at)
            if not self._write_with_weasyprint(html, path):
                write_text_pdf(markdown, path)

        return paths

    def render_markdown(self, state: MissionState, *, generated_at: str) -> str:
        return self._render_template(
            "report.md.j2",
            state=state,
            generated_at=generated_at,
            state_json=json.dumps(state, indent=2, sort_keys=True),
        ) or self._render_markdown_fallback(state, generated_at=generated_at)

    def render_html(self, state: MissionState, *, markdown: str, generated_at: str) -> str:
        return self._render_template(
            "report.html.j2",
            state=state,
            markdown=markdown,
            generated_at=generated_at,
        ) or self._render_html_fallback(markdown)

    def _render_template(self, template_name: str, **context: Any) -> str | None:
        try:
            from jinja2 import Environment, FileSystemLoader, select_autoescape
        except Exception:
            return None
        template_path = self.templates_dir / template_name
        if not template_path.exists():
            return None
        env = Environment(
            loader=FileSystemLoader(self.templates_dir),
            autoescape=select_autoescape(enabled_extensions=("html", "xml")),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        return env.get_template(template_name).render(**context)

    @staticmethod
    def _write_with_weasyprint(html: str, path: Path) -> bool:
        try:
            from weasyprint import HTML
        except Exception:
            return False
        try:
            HTML(string=html).write_pdf(path)
        except Exception:
            return False
        return True

    @staticmethod
    def _build_stem(target: str, generated_at: str) -> str:
        safe_target = re.sub(r"[^A-Za-z0-9_.-]+", "_", target).strip("_") or "target"
        safe_time = generated_at.replace(":", "").replace("+", "Z")
        return f"multirecon_{safe_target}_{safe_time}"

    @staticmethod
    def _render_markdown_fallback(state: MissionState, *, generated_at: str) -> str:
        lines = [
            "# MultiRecon AI Reconnaissance Report",
            "",
            f"- Target: `{state['target']}`",
            f"- Scope: `{', '.join(state['scope'])}`",
            f"- Mode: `{state['mission_type']}`",
            f"- Generated: `{generated_at}`",
            "",
            "## Executive Summary",
            "",
            f"- Completed agents: `{', '.join(state['completed_agents']) or 'none'}`",
            f"- Errors: `{len(state['errors'])}`",
            f"- Correlated findings: `{len(state['correlations'])}`",
            "",
            "## Correlated Findings",
            "",
        ]
        for finding in state["correlations"]:
            lines.extend(
                [
                    f"### {finding.get('title', 'Finding')}",
                    "",
                    f"- Risk: `{finding.get('risk', 'info')}`",
                    f"- Recommendation: {finding.get('recommendation', 'Review manually.')}",
                    "",
                    "Evidence:",
                ]
            )
            for evidence in finding.get("evidence", []):
                lines.append(f"- {evidence}")
            lines.append("")

        lines.extend(
            [
                "## Raw Findings",
                "",
                "```json",
                json.dumps(state, indent=2, sort_keys=True),
                "```",
                "",
            ]
        )
        return "\n".join(lines)

    @staticmethod
    def _render_html_fallback(markdown: str) -> str:
        escaped = (
            markdown.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        return (
            "<!doctype html><html><head><meta charset='utf-8'>"
            "<style>body{font-family:Arial,sans-serif;line-height:1.45;margin:40px;}"
            "pre{white-space:pre-wrap;background:#f5f5f5;padding:12px;}"
            "</style></head><body><pre>"
            f"{escaped}</pre></body></html>"
        )
