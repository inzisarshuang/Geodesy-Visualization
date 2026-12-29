"""geodesy_visualization.cli
===========================

功能概述:
    提供 Geodesy-Visualization 的统一 workflow 编排入口，将地图、剖面、
    时序和基线图统一为同一个配置驱动命令。

函数说明:
    ``build_parser``:
        构建统一 workflow 子命令解析器。
    ``main``:
        根据子命令分派到正式 workflow 入口。
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from geodesy_visualization.io import parse_vector_formats


def build_parser() -> argparse.ArgumentParser:
    """Build the unified configuration-driven visualization CLI."""
    parser = argparse.ArgumentParser(prog="geodesy-visualization")
    subparsers = parser.add_subparsers(dest="workflow", required=True)
    for name, description in (
        ("study-area", "Render study-area maps with ordered PyGMT figure operations."),
        ("deformation-map", "Render deformation maps over DEM or optical basemaps."),
        ("deformation-profile", "Render deformation maps and profile comparisons."),
        ("timeseries-map", "Render geographic time-series panels."),
        ("timeseries-aux", "Render deformation and auxiliary time series."),
        ("baseline_plot", "Render an Analysis temporal-perpendicular baseline plot."),
    ):
        command = subparsers.add_parser(name, help=description)
        command.add_argument("--config", type=Path, required=True)
        if name == "baseline_plot":
            command.add_argument("--case")
        command.add_argument("--dry-run", action="store_true")
        command.add_argument(
            "--vector-formats",
            type=parse_vector_formats,
            metavar="FORMATS",
            help="Override the CFG companion formats with pdf, eps, or pdf,eps. An empty value disables companions.",
        )
    return parser


def _load_workflow_main(workflow: str):
    """Import and return one workflow entry point only after CLI validation."""
    if workflow == "baseline_plot":
        from geodesy_visualization.workflows.insar.baseline_plot import main
    elif workflow == "study-area":
        from geodesy_visualization.workflows.cartography.study_area import main
    elif workflow == "deformation-map":
        from geodesy_visualization.workflows.insar.deformation_map import main
    elif workflow == "deformation-profile":
        from geodesy_visualization.workflows.insar.deformation_profile import main
    elif workflow == "timeseries-map":
        from geodesy_visualization.workflows.insar.timeseries_map import main
    else:
        from geodesy_visualization.workflows.insar.timeseries_aux import main
    return main


def _forwarded_arguments(config: Path, options: argparse.Namespace) -> list[str]:
    """Build one workflow argument vector from a resolved CFG path."""
    forwarded = ["--config", str(config)]
    if options.dry_run:
        forwarded.append("--dry-run")
    if options.vector_formats is not None:
        forwarded.extend(["--vector-formats", ",".join(options.vector_formats)])
    if options.workflow == "baseline_plot" and options.case is not None:
        forwarded.extend(["--case", options.case])
    return forwarded


def main(arguments: Sequence[str] | None = None) -> int:
    """Dispatch one configured visualization workflow."""
    options = build_parser().parse_args(arguments)
    workflow_main = _load_workflow_main(options.workflow)
    returned = workflow_main(_forwarded_arguments(options.config, options))
    return 0 if returned is None else int(returned)


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = ["build_parser", "main"]
