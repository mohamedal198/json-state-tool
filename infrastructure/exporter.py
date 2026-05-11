"""
Infrastructure layer — HTML report generation using Jinja2.
"""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from domain.models import AnalysisReport

# Template directory lives next to this package
_TEMPLATE_DIR = Path(__file__).parent.parent / "templates"


def export_html(report: AnalysisReport, output_path: Path) -> None:
    """Render *report* to an HTML file at *output_path*."""
    env = Environment(
        loader=FileSystemLoader(str(_TEMPLATE_DIR)),
        autoescape=select_autoescape(["html"]),
    )
    template = env.get_template("report.html.j2")
    context = report.to_template_context()
    html = template.render(**context)
    output_path.write_text(html, encoding="utf-8")
