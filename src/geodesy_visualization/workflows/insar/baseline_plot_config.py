"""
geodesy_visualization.workflows.insar.baseline_plot_config
====================================================

功能概述:
    严格读取 InSAR 基线图多 case 配置，以项目根目录解析输入输出
    路径，并在导入 Matplotlib 前完成参数与路径边界校验。

函数说明:
    ``BaselinePlotCase``:
        表示一个已完全解析的基线图绘制请求。
    ``load_baseline_plot_config``:
        读取并校验 ``[project]``、``[defaults]`` 和 ``[case:name]``。
    ``select_baseline_plot_case``:
        从有序 case 中选择唯一待执行请求。
"""

from __future__ import annotations

import configparser
import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from geodesy_visualization.io import parse_vector_formats
from geodesy_visualization.project_layout import VisualizationProjectLayout


_CASE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\Z")
_COLOR = re.compile(r"#[0-9A-Fa-f]{6}\Z")
_DATE_FORMAT = re.compile(r"(?:%[Ymd]|[ ./-])+\Z")
_KEYS = {
    "project",
    "processing_root",
    "baseline_manifest",
    "output_file",
    "output",
    "vector_formats",
    "title",
    "dpi",
    "figsize",
    "y_top_extra",
    "y_bottom_extra",
    "python_font_dir",
    "matlab_font_family",
    "matlab_output",
    "title_label_font_size",
    "tick_font_size",
    "legend_font_size",
    "font_weight",
    "xlabel",
    "ylabel",
    "date_format",
    "date_tick_unit",
    "date_tick_interval",
    "date_tick_rotation",
    "y_tick_interval",
    "line_color",
    "slave_color",
    "reference_color",
    "grid_color",
    "show_grid",
    "line_label",
    "slave_label",
    "reference_label",
}
_DEFAULTS = {
    "title": "Baselines Distribution",
    "dpi": "300",
    "figsize": "10.5, 6.2",
    "y_top_extra": "50",
    "y_bottom_extra": "0",
    "python_font_dir": "",
    "matlab_font_family": "FreeSans",
    "matlab_output": "",
    "title_label_font_size": "18",
    "tick_font_size": "16",
    "legend_font_size": "14",
    "font_weight": "bold",
    "xlabel": "SLC Images Acquire Date",
    "ylabel": "Perpendicular Baselines (m)",
    "date_format": "%Y-%m",
    "date_tick_unit": "month",
    "date_tick_interval": "1",
    "date_tick_rotation": "45",
    "y_tick_interval": "100",
    "line_color": "#333333",
    "slave_color": "#0000FF",
    "reference_color": "#FF0000",
    "grid_color": "#D9D9D9",
    "show_grid": "true",
    "line_label": "perpendicular baselines",
    "slave_label": "slave SLC images",
    "reference_label": "reference SLC image",
}


@dataclass(frozen=True)
class BaselinePlotCase:
    """Store one project-confined baseline visualization request."""

    name: str
    project_root: Path
    baseline_manifest: Path
    output: Path
    title: str
    dpi: int
    figsize: tuple[float, float]
    y_top_extra: float
    y_bottom_extra: float
    python_font_dir: Path | None
    matlab_font_family: str
    matlab_output: Path | None
    title_label_font_size: float
    tick_font_size: float
    legend_font_size: float
    font_weight: str
    xlabel: str
    ylabel: str
    date_format: str
    date_tick_unit: str
    date_tick_interval: int
    date_tick_rotation: float
    y_tick_interval: float
    line_color: str
    slave_color: str
    reference_color: str
    grid_color: str
    show_grid: bool
    line_label: str
    slave_label: str
    reference_label: str
    vector_formats: tuple[str, ...] = ()


def _within(path: Path, root: Path, label: str) -> Path:
    """Resolve a path and reject values outside the configured project."""

    resolved = path.expanduser().resolve()
    try:
        resolved.relative_to(root)
    except ValueError as error:
        raise ValueError(f"{label} must stay inside project root: {root}") from error
    return resolved


def _section_values(
    section: configparser.SectionProxy, source: Path
) -> dict[str, str]:
    """Validate and normalize keys before merging defaults and case values."""

    unknown = sorted(set(section) - _KEYS)
    if unknown:
        raise ValueError(f"{source}: unknown key in [{section.name}]: {unknown[0]}")
    values = {key: value.strip() for key, value in section.items()}
    if "output" in values:
        values.setdefault("output_file", values.pop("output"))
    return values


def _positive_integer(value: str, key: str, source: Path) -> int:
    """Parse a positive integer configuration value."""

    try:
        parsed = int(value)
    except ValueError as error:
        raise ValueError(f"{source}: {key} must be a positive integer") from error
    if parsed < 1:
        raise ValueError(f"{source}: {key} must be a positive integer")
    return parsed


def _nonnegative_float(value: str, key: str, source: Path) -> float:
    """Parse a finite, non-negative floating-point configuration value."""

    try:
        parsed = float(value)
    except ValueError as error:
        raise ValueError(f"{source}: {key} must be a non-negative number") from error
    if not math.isfinite(parsed) or parsed < 0:
        raise ValueError(f"{source}: {key} must be a non-negative number")
    return parsed


def _positive_float(value: str, key: str, source: Path) -> float:
    """Parse a finite, positive floating-point configuration value."""

    try:
        parsed = float(value)
    except ValueError as error:
        raise ValueError(f"{source}: {key} must be a positive number") from error
    if not math.isfinite(parsed) or parsed <= 0:
        raise ValueError(f"{source}: {key} must be a positive number")
    return parsed


def _rotation(value: str, source: Path) -> float:
    """Parse a finite date-label rotation within one full turn."""

    try:
        parsed = float(value)
    except ValueError as error:
        raise ValueError(
            f"{source}: date_tick_rotation must be between -360 and 360"
        ) from error
    if not math.isfinite(parsed) or not -360 <= parsed <= 360:
        raise ValueError(
            f"{source}: date_tick_rotation must be between -360 and 360"
        )
    return parsed


def _choice(
    value: str, key: str, choices: set[str], source: Path
) -> str:
    """Normalize a case-insensitive value from one closed vocabulary."""

    parsed = value.strip().lower()
    if parsed not in choices:
        allowed = ", ".join(sorted(choices))
        raise ValueError(f"{source}: {key} must be one of: {allowed}")
    return parsed


def _boolean(value: str, key: str, source: Path) -> bool:
    """Parse the Boolean spellings shared with the MATLAB CFG reader."""

    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{source}: {key} must be a Boolean value")


def _color(value: str, key: str, source: Path) -> str:
    """Parse one shared hexadecimal RGB color."""

    parsed = value.strip()
    if not _COLOR.fullmatch(parsed):
        raise ValueError(f"{source}: {key} must use #RRGGBB")
    return parsed.upper()


def _date_display_format(value: str, source: Path) -> str:
    """Validate the small strftime subset shared by Python and MATLAB."""

    parsed = value.strip()
    if not parsed or not _DATE_FORMAT.fullmatch(parsed) or "%" not in parsed:
        raise ValueError(
            f"{source}: date_format supports %Y, %m, %d and space, -, /, . separators"
        )
    return parsed


def _figsize(value: str, source: Path) -> tuple[float, float]:
    """Parse a positive width/height pair in inches."""

    fields = value.replace(",", " ").split()
    if len(fields) != 2:
        raise ValueError(f"{source}: figsize must contain two positive numbers")
    try:
        parsed = tuple(float(field) for field in fields)
    except ValueError as error:
        raise ValueError(
            f"{source}: figsize must contain two positive numbers"
        ) from error
    if any(not math.isfinite(number) or number <= 0 for number in parsed):
        raise ValueError(f"{source}: figsize must contain two positive numbers")
    return parsed  # type: ignore[return-value]


def load_baseline_plot_config(path: Path) -> tuple[BaselinePlotCase, ...]:
    """Load ordered, fully resolved baseline plot cases from one cfg file."""

    source = Path(path).expanduser().resolve(strict=True)
    parser = configparser.ConfigParser(interpolation=None, strict=True)
    try:
        with source.open("r", encoding="utf-8") as stream:
            parser.read_file(stream)
    except configparser.Error as error:
        raise ValueError(f"invalid baseline plot configuration {source}: {error}") from error
    if not parser.has_section("project"):
        raise ValueError(f"{source}: missing [project] section")
    project = parser["project"]
    unknown_project = sorted(set(project) - {"root"})
    if unknown_project:
        raise ValueError(f"{source}: unknown key in [project]: {unknown_project[0]}")
    root_value = project.get("root", "").strip()
    if not root_value:
        raise ValueError(f"{source}: [project] root is required")
    root_candidate = Path(root_value).expanduser()
    root = (
        root_candidate
        if root_candidate.is_absolute()
        else source.parent / root_candidate
    ).resolve(strict=True)
    defaults = dict(_DEFAULTS)
    if parser.has_section("defaults"):
        defaults.update(_section_values(parser["defaults"], source))
    cases: list[BaselinePlotCase] = []
    for section_name in parser.sections():
        if section_name in {"project", "defaults"}:
            continue
        if not section_name.startswith("case:"):
            raise ValueError(f"{source}: unsupported section [{section_name}]")
        name = section_name.removeprefix("case:").strip()
        if not _CASE_NAME.fullmatch(name):
            raise ValueError(f"{source}: unsafe or empty case name: {name!r}")
        section = parser[section_name]
        values = dict(defaults)
        values.update(_section_values(section, source))
        missing = [key for key in ("baseline_manifest",) if not values.get(key)]
        has_layout = bool(values.get("project") and values.get("processing_root"))
        if not values.get("output_file") and not has_layout:
            missing.append("output_file or project/processing_root")
        if missing:
            raise ValueError(
                f"{source}: [{section_name}] missing keys: {', '.join(missing)}"
            )
        manifest_value = Path(values["baseline_manifest"]).expanduser()
        manifest = _within(
            manifest_value if manifest_value.is_absolute() else root / manifest_value,
            root,
            "baseline manifest",
        )
        if not manifest.is_file() or manifest.stat().st_size == 0:
            raise FileNotFoundError(f"baseline manifest not found or empty: {manifest}")
        if values.get("output_file"):
            output_value = Path(values["output_file"]).expanduser()
            output = _within(
                output_value if output_value.is_absolute() else root / output_value,
                root,
                "plot output",
            )
        else:
            layout = VisualizationProjectLayout.bind(
                root, values["project"], values["processing_root"]
            )
            output = layout.publication("baseline_plot") / "baseline_plot.png"
        matlab_output: Path | None = None
        if values.get("matlab_output"):
            matlab_value = Path(values["matlab_output"]).expanduser()
            matlab_output = _within(
                matlab_value if matlab_value.is_absolute() else root / matlab_value,
                root,
                "MATLAB plot output",
            )
        python_font_dir: Path | None = None
        if values.get("python_font_dir"):
            font_dir_value = Path(values["python_font_dir"]).expanduser()
            python_font_dir = (
                font_dir_value
                if font_dir_value.is_absolute()
                else source.parent / font_dir_value
            ).resolve()
            if not python_font_dir.is_dir():
                raise ValueError(
                    f"{source}: python_font_dir is not a directory: "
                    f"{python_font_dir}"
                )
            if not any(
                font_file
                for pattern in ("*.ttf", "*.otf")
                for font_file in python_font_dir.rglob(pattern)
            ):
                raise ValueError(
                    f"{source}: python_font_dir contains no TTF or OTF fonts: "
                    f"{python_font_dir}"
                )
        cases.append(
            BaselinePlotCase(
                name=name,
                project_root=root,
                baseline_manifest=manifest,
                output=output,
                vector_formats=parse_vector_formats(values.get("vector_formats", "")),
                title=values["title"] or _DEFAULTS["title"],
                dpi=_positive_integer(values["dpi"], "dpi", source),
                figsize=_figsize(values["figsize"], source),
                y_top_extra=_nonnegative_float(
                    values["y_top_extra"], "y_top_extra", source
                ),
                y_bottom_extra=_nonnegative_float(
                    values["y_bottom_extra"], "y_bottom_extra", source
                ),
                python_font_dir=python_font_dir,
                matlab_font_family=(
                    values["matlab_font_family"]
                    or _DEFAULTS["matlab_font_family"]
                ),
                matlab_output=matlab_output,
                title_label_font_size=_positive_float(
                    values["title_label_font_size"], "title_label_font_size", source
                ),
                tick_font_size=_positive_float(
                    values["tick_font_size"], "tick_font_size", source
                ),
                legend_font_size=_positive_float(
                    values["legend_font_size"], "legend_font_size", source
                ),
                font_weight=_choice(
                    values["font_weight"],
                    "font_weight",
                    {"normal", "bold"},
                    source,
                ),
                xlabel=values["xlabel"] or _DEFAULTS["xlabel"],
                ylabel=values["ylabel"] or _DEFAULTS["ylabel"],
                date_format=_date_display_format(values["date_format"], source),
                date_tick_unit=_choice(
                    values["date_tick_unit"],
                    "date_tick_unit",
                    {"day", "month", "year"},
                    source,
                ),
                date_tick_interval=_positive_integer(
                    values["date_tick_interval"], "date_tick_interval", source
                ),
                date_tick_rotation=_rotation(values["date_tick_rotation"], source),
                y_tick_interval=_positive_float(
                    values["y_tick_interval"], "y_tick_interval", source
                ),
                line_color=_color(values["line_color"], "line_color", source),
                slave_color=_color(values["slave_color"], "slave_color", source),
                reference_color=_color(
                    values["reference_color"], "reference_color", source
                ),
                grid_color=_color(values["grid_color"], "grid_color", source),
                show_grid=_boolean(values["show_grid"], "show_grid", source),
                line_label=values["line_label"] or _DEFAULTS["line_label"],
                slave_label=values["slave_label"] or _DEFAULTS["slave_label"],
                reference_label=(
                    values["reference_label"] or _DEFAULTS["reference_label"]
                ),
            )
        )
    if not cases:
        raise ValueError(f"{source}: at least one [case:name] section is required")
    return tuple(cases)


def select_baseline_plot_case(
    cases: Sequence[BaselinePlotCase], name: str | None
) -> BaselinePlotCase:
    """Select a named case, requiring a name only when multiple cases exist."""

    if name is None:
        if len(cases) != 1:
            raise ValueError("--case is required when configuration has multiple cases")
        return cases[0]
    for case in cases:
        if case.name == name:
            return case
    raise ValueError(f"unknown case: {name}")


__all__ = [
    "BaselinePlotCase",
    "load_baseline_plot_config",
    "select_baseline_plot_case",
]
