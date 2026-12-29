# Geodesy-Visualization

Geodesy-Visualization is a configuration-driven toolkit for deformation maps, DEM or optical basemaps, and deformation profiles. It combines strict cfg interfaces, bounded-memory geospatial processing, and reusable PyGMT drawing primitives.

Geodesy-Visualization 是一个配置驱动的科研绘图库，用于绘制形变地图、DEM 或光学底图以及形变剖面。仓库整合了严格的 cfg 接口、低内存地理数据处理和可复用的 PyGMT 绘图功能。

The repository now uses the engine-neutral name `Geodesy-Visualization`. The
legacy `PyGMT-Plotter` absolute path remains as a temporary compatibility
symlink; Python imports, workflow entry points, and cfg contracts are unchanged.

仓库现已使用不绑定绘图引擎的 `Geodesy-Visualization` 名称。旧的
`PyGMT-Plotter` 绝对路径暂由兼容软链接保留；Python 导入、工作流入口和 cfg
契约均未改变。

## 1. Repository Scope / 仓库定位

This repository owns publication visualization and reusable, analysis-neutral drawing
backends. It consumes plot-ready GeoTIFF, GRD, and standardized geographic tables;
processing-format conversion remains in `envInSAR` and does not enter `envPlot`.

本仓库负责最终制图和可复用、与分析方法解耦的绘图后端。它只读取已准备好的
GeoTIFF、GRD 和标准地理表；处理格式转换保留在 `envInSAR`，不进入 `envPlot`。

Stage-owned scientific quicklooks remain with the processing command that creates the
result; maps, profiles, time-series panels, and other secondary renderings belong here.

各处理阶段原生科学质检图仍由生成结果的命令负责；地图、剖面、时序子图和其他二次
渲染由本仓库负责。

## 2. Project Structure / 项目结构

```text
Geodesy-Visualization/
├── AGENTS.md                         # coding baseline / 代码基线
├── CONTRIBUTING.md                   # contribution workflow / 开发流程
├── pyproject.toml                    # installable package metadata / 可安装包元数据
├── cpt/                              # shared color palettes / 公共色带
├── config_examples/                  # workflow cfg examples / 流程配置示例
├── docs/development/                 # engineering rules / 工程规则
├── src/geodesy_visualization/            # new public Python package / 新公共 Python 包
│   ├── io.py                         # canonical config and file I/O / 正式配置与文件 I/O
│   ├── geo.py                        # view geometry and sampling / 视图几何与采样
│   ├── figure_ops/                    # ordered PyGMT operation plans / 有序 PyGMT 操作计划
│   │   ├── model.py                   # Figure/Panel/Layer plans / 图、面板与图层计划
│   │   ├── executor.py                # shared lazy executor / 公共延迟执行器
│   │   └── *_layers.py                # registered workflow handlers / 工作流图层处理器
│   ├── workflows/cartography/
│   │   └── study_area.py              # study-area and footprint workflow / 研究区与 footprint 流程
│   ├── workflows/insar/
│   │   ├── baseline_plot.py           # baseline_plot workflow / 基线绘图流程
│   │   ├── baseline_plot_config.py    # baseline_plot CFG / 基线绘图配置
│   │   ├── baseline_plot_core.py      # baseline_plot data/rendering / 数据与渲染
│   │   ├── deformation_map.py        # canonical deformation-map workflow / 正式形变地图流程
│   │   ├── deformation_profile.py    # canonical deformation-profile workflow / 正式形变剖面流程
│   │   ├── timeseries_aux.py         # canonical auxiliary-series workflow / 正式辅助时序流程
│   │   └── timeseries_map.py         # canonical spatial time-series workflow / 正式空间时序流程
│   ├── backends/
│   │   ├── matplotlib.py             # canonical Matplotlib backend / 正式 Matplotlib 后端
│   │   └── pygmt.py                  # canonical PyGMT backend / 正式 PyGMT 后端
├── fonts/                            # bundled publication fonts / 内置论文绘图字体
├── lib/
│   ├── pygmt_io.py                   # compatibility import / 兼容导入
│   ├── pygmt_geo.py                  # spatial processing / 空间处理
│   └── pygmt_visual.py               # compatibility import / 兼容导入
├── config_examples/deformation_map/         # cfg + data example / 配置与数据示例
├── config_examples/study_area/              # study-area cfg + fixtures / 研究区配置与数据
├── config_examples/deformation_profile/    # cfg + data example / 配置与数据示例
├── config_examples/timeseries_map/         # cfg + data example / 配置与数据示例
├── config_examples/timeseries_aux/        # cfg + data example / 配置与数据示例
├── tests/                            # regression tests / 回归测试
└── requirements.txt                  # Python dependencies / Python 依赖
```

The tracked example datasets allow both workflows to run after cloning. Generated GRD files and figures are ignored by Git.

仓库已跟踪两套示例数据，克隆后即可运行两个流程；生成的 GRD 和图片由 Git 忽略。

### 2.1 Documentation / 文档入口

- Project usage: this `README.md`.<br>项目使用说明：当前 `README.md`。
- Development entry points: [AGENTS.md](AGENTS.md) and [CONTRIBUTING.md](CONTRIBUTING.md).<br>开发入口：上述两个文件。
- Engineering baseline: [docs/development/README.md](docs/development/README.md).<br>工程规范入口：上述链接。
- Scientific conventions: [docs/development/scientific_conventions.md](docs/development/scientific_conventions.md).<br>科学数据约定：上述链接。
- Workflow parameters: [footprint.cfg](config_examples/study_area/footprint.cfg), [deformation_map.cfg](config_examples/deformation_map/deformation_map.cfg), and [deformation_profile.cfg](config_examples/deformation_profile/deformation_profile.cfg).<br>流程参数说明：上述示例 cfg。

## 3. Workflow Overview / 流程总览

All PyGMT workflows now use the same internal path established by `footprint`:
the cfg is validated, compiled into immutable `FigurePlan` / `PanelPlan` /
`LayerOperation` objects, and executed by registered layer handlers. Routine
workflows keep compact domain cfg files; only advanced study-area composition
requires users to write ordered `figure.*` sections. `--dry-run` performs input
validation and prints the compiled order without importing PyGMT or creating a
figure.

所有 PyGMT 工作流现已统一采用 `footprint` 建立的内部路径：先校验 cfg，再编译为
不可变的 `FigurePlan` / `PanelPlan` / `LayerOperation`，最后由注册图层 handler
执行。常规工作流仍使用简洁的领域 cfg；只有高级研究区组合图需要用户直接编写
有序 `figure.*` section。`--dry-run` 会校验输入并打印编译顺序，但不会导入
PyGMT 或创建 Figure。

### 3.1 Study Area And Data Footprints / 研究区与数据 Footprint

The `study-area` workflow represents one figure as an ordered sequence of
PyGMT-oriented operations. Section names follow
`figure.<pygmt_method>.<optional_scientific_semantics>.<optional_instance_id>`;
for example, `figure.grdimage.dem`, `figure.plot.faults`,
`figure.plot.footprint.reference`, and `figure.meca.mainshock`. The operation
sections execute from top to bottom, so their order also controls map stacking.

`study-area` 将一张图表示为有序的 PyGMT 操作序列。section 名称统一采用
`figure.<pygmt方法>.<可选科学语义>.<可选实例名>`，例如
`figure.grdimage.dem`、`figure.plot.faults`、
`figure.plot.footprint.reference` 和 `figure.meca.mainshock`。绘图 section
自上而下执行，因此配置顺序同时决定地图叠加顺序。

`footprint` is the canonical term for a satellite image or data product's
spatial extent. Add another product by adding another
`[figure.plot.footprint.<id>]` section; do not use `coverage` as an alias.
The `publication_sidecar` layout keeps the main map dominant while placing
location insets and supporting elements in a compact publication composition.

`footprint` 是卫星影像或数据产品空间覆盖范围的统一术语。增加新产品时添加
新的 `[figure.plot.footprint.<id>]`，不再使用 `coverage` 别名。
`publication_sidecar` 版式以主地图为核心，并紧凑组织定位 inset 和辅助图面要素。

PyGMT-native parameter names such as `region`, `projection`, `grid`, `cmap`,
`data`, `pen`, `fill`, `position`, and `transparency` are preserved. The
workflow adds only bounded project/scientific keys such as `enabled`, `source`,
`layout`, and `kinematic_field`, plus publication controls that have no direct
PyGMT keyword equivalent: `map_scale_height`, `symbol_offset`, `line_length`,
`front_spacing`, `front_size`, and `text_offset`. Unknown sections and keys
fail before drawing.

CFG 尽量直接沿用 `region`、`projection`、`grid`、`cmap`、`data`、`pen`、
`fill`、`position` 和 `transparency` 等 PyGMT 参数名；工作流只增加
`enabled`、`source`、`layout` 和 `kinematic_field` 等有限项目/科学字段，
以及 PyGMT 没有直接同名参数的出版控制：`map_scale_height`、
`symbol_offset`、`line_length`、`front_spacing`、`front_size` 和
`text_offset`。未知 section 或 key 会在绘图前报错。

```bash
geodesy-visualization study-area \
  --config <project>/config/visualization/study_area_lt1.cfg
```

### 3.2 Deformation Map / 形变地图

The deformation-map workflow prepares plot-ready GeoTIFF or standardized lon/lat TXT as a temporary GMT GRD and draws it over a DEM, optical image, or blank basemap.

形变地图 workflow 将已准备的 GeoTIFF 或标准经纬度 TXT 临时生成 GMT GRD，
并叠加到 DEM、光学影像或空白底图。

Use `map_font_title` for the title and `map_font_annot_primary` for longitude and latitude ticks. `map_font_label` applies to names set by `map_x_label` and `map_y_label`. For GMT text such as `16p,Helvetica-Bold,black`, choose `Helvetica` for regular weight or `Helvetica-Bold` for bold.

`map_font_title` 控制图题，`map_font_annot_primary` 控制经纬度刻度。`map_font_label` 控制 `map_x_label` 与 `map_y_label` 所设置的轴名。GMT 字体规格示例为 `16p,Helvetica-Bold,black`，常规和粗体分别使用 `Helvetica` 和 `Helvetica-Bold`。

Each example CFG explains the purpose, units, and activation conditions next to its settings. Deformation maps and profiles share map style keys. Spatial time-series panels support responsive fonts and explicit per-element font overrides. See the [style CFG contract](docs/development/style_cfg_contract.md).

各示例 CFG 在参数旁说明用途、单位和生效条件。形变地图和剖面地图共享地图样式参数。空间时序图支持自适应字号，各元素也可单独指定完整字体。[样式 CFG 契约](docs/development/style_cfg_contract.md)

The installed `geodesy-visualization` command is the formal workflow
orchestrator. All runnable examples are kept under
`config_examples/<workflow>/`, with each directory containing
its cfg and input data.

已安装的 `geodesy-visualization` 命令是正式流程编排入口。所有配置与数据示例
统一位于 `config_examples/<workflow>/`。

```bash
geodesy-visualization deformation-map --config <project>/config/visualization/deformation_map.cfg
geodesy-visualization study-area --config <project>/config/visualization/study_area_lt1.cfg
geodesy-visualization deformation-profile --config <project>/config/visualization/deformation_profile.cfg
geodesy-visualization timeseries-map --config <project>/config/visualization/timeseries_map.cfg
geodesy-visualization timeseries-aux --config <project>/config/visualization/timeseries_aux.cfg
geodesy-visualization baseline_plot --config <project>/config/visualization/baseline_plot.cfg --case <name>
```

1. Read and validate the cfg file, including paths, units, color limits, transparency, and styles.<br>读取并校验 cfg 中的路径、单位、色标范围、透明度和样式。
2. Convert the enabled SBAS and PSI datasets to GMT GRD using windowed raster or chunked table reads.<br>通过栅格窗口或文本分块读取，将启用的 SBAS 和 PSI 数据转换为 GMT GRD。
3. Draw the selected basemap, deformation grid or scatter points, target regions, colorbar, scale, and north arrow.<br>绘制选定底图、形变网格或散点、目标区域、色标、比例尺和指北针。
4. Save each completed figure through a temporary sibling file and atomic replacement.<br>通过同目录临时文件和原子替换安全保存每张完整图片。

### 3.3 Deformation Profiles / 形变剖面

The deformation-profile workflow compares two deformation datasets on separate maps and along common named profile tracks.

形变剖面 workflow 在独立地图和公共命名剖线上对比两套形变数据。

1. Normalize both dataset configurations and prepare their GMT grids.<br>归一化两套数据配置并准备 GMT 网格。
2. Generate evenly spaced named tracks from configured start and end coordinates.<br>根据配置的起止坐标生成等间距命名轨迹。
3. Sample both grids along every track and calculate cumulative WGS84 distance.<br>沿每条轨迹采样两套网格并计算 WGS84 累计距离。
4. Export one map per dataset and optional line or scatter comparison figures per track.<br>为每套数据输出地图，并按剖线选择输出折线或散点对比图。

### 3.4 Baseline Plot / 基线绘图

`geodesy-visualization baseline_plot` reads a completed
`baseline_manifest.json` from Geodesy-Analysis, validates its referenced
four-column network, and draws acquisition nodes and selected interferogram
pairs. It does not invoke GAMMA or modify Analysis products.

`geodesy-visualization baseline_plot` 读取 Geodesy-Analysis 发布的
`baseline_manifest.json`，校验其引用的四列基线网络，并绘制
影像节点与已选干涉对。该流程不调用 GAMMA，也不修改 Analysis
产品。

### 3.5 Library Responsibilities / 函数库职责

The time-series workflows provide cfg-driven geographic panels and shared-date-axis deformation/auxiliary figures. Example inputs live under `config_examples/<workflow>/data`; project publication outputs belong under `<processing_root>/FIGURES/PUBLICATION/<WORKFLOW>/`.

时序 workflow 提供 cfg 驱动的地理子图和共享日期轴的形变/辅助时序图。示例输入位于 `config_examples/<workflow>/data`，正式项目图统一位于 `<processing_root>/FIGURES/PUBLICATION/<WORKFLOW>/`。

- `src/geodesy_visualization/io.py`: canonical strict cfg parsing, path resolution, parameter validation, temporary files, atomic replacement, and GDAL command wrappers.<br>正式负责严格 cfg 解析、路径处理、参数校验、临时文件、原子替换和 GDAL 命令封装。
- `src/geodesy_visualization/geo.py`: canonical figure-oriented grid-region inspection, profile-track geometry, and profile sampling.<br>正式负责面向图件的网格范围读取、剖面轨迹几何和剖面采样。
- `src/geodesy_visualization/grid_preparation.py`: validates plot-ready geographic GeoTIFF or named lon/lat tables, applies display scaling, and creates temporary GMT grids.<br>校验已准备的地理 GeoTIFF 或具名经纬度表，应用显示缩放并生成临时 GMT 网格。
- `src/geodesy_visualization/styles.py`: shared cfg font/colorbar metadata parsers and CPT-reference resolver; the scope contract is documented in `docs/development/style_cfg_contract.md`.<br>统一的 cfg 字体/色标元数据解析器和 CPT 引用解析器；作用域契约见 `docs/development/style_cfg_contract.md`。
- `src/geodesy_visualization/figure_ops/`: strict ordered Figure-plan parsing, operation dispatch, footprint/fault preparation, and PyGMT version adapters.<br>严格的有序 Figure 计划解析、操作分派、footprint/断层准备及 PyGMT 版本适配。
- `src/geodesy_visualization/workflows/cartography/study_area.py`: canonical study-area and product-footprint orchestration.<br>正式的研究区与产品 footprint 制图编排。
- `lib/pygmt_io.py`: compatibility re-export for existing imports; it contains no separate implementation.<br>为现有导入路径提供兼容重导出，不包含独立实现。
- `lib/pygmt_geo.py`: compatibility re-export for grid preparation and geo views; the unused scientific `add_tifs` remains temporarily as a deprecated compatibility API.<br>临时网格准备和地理视图的兼容重导出；无生产调用的科学运算 `add_tifs` 暂作为已弃用兼容 API 保留。
- `src/geodesy_visualization/backends/pygmt.py`: canonical PyGMT figure state, map layers, profile plots, annotations, legends, and final figure output.<br>正式负责 PyGMT 图形状态、地图图层、剖面图、注记、图例和最终图片输出。
- `src/geodesy_visualization/backends/matplotlib.py`: analysis-neutral array panels, target-series figures, InSAR/GNSS comparison composition, and bundled-font registration.<br>正式负责与 Analysis 解耦的数组子图、目标时序图、InSAR/GNSS 对比图组合及内置字体注册。
- `src/geodesy_visualization/workflows/insar/timeseries_aux.py`: canonical cfg-driven deformation and auxiliary-series workflow.<br>正式的 cfg 驱动形变与辅助时序工作流。
- `src/geodesy_visualization/workflows/insar/timeseries_map.py`: canonical cfg-driven multi-epoch deformation-map workflow.<br>正式的 cfg 驱动多期形变地图工作流。
- `src/geodesy_visualization/workflows/insar/baseline_plot.py`: provides the unified `baseline_plot` workflow entry.<br>提供统一的 `baseline_plot` 工作流入口。
- `src/geodesy_visualization/workflows/insar/baseline_plot_config.py`: validates the shared CFG.<br>校验共享 CFG。
- `src/geodesy_visualization/workflows/insar/baseline_plot_core.py`: validates Analysis baseline products and atomically publishes the plot.<br>校验 Analysis 基线产品并原子发布图件。
- `src/geodesy_visualization/workflows/insar/deformation_map.py`: canonical cfg-driven DEM/optical deformation-map orchestration using formal package grid preparation.<br>正式的 cfg 驱动 DEM/光学形变地图编排，直接使用正式 package 临时网格准备接口。
- `src/geodesy_visualization/workflows/insar/deformation_profile.py`: canonical cfg-driven map, shared-track sampling, and line/scatter profile orchestration.<br>正式的 cfg 驱动地图、公共轨迹采样及折线/散点剖面编排。
- `lib/pygmt_visual.py`: compatibility re-export for existing imports; it contains no separate implementation.<br>为现有绘图器导入路径提供兼容重导出，不包含独立实现。
- `config_examples/<workflow>/`: workflow cfg and input-data examples.<br>各工作流的 cfg 与输入数据示例。

## 4. Dependencies And Installation / 环境与安装

### 4.1 Core Requirements / 核心依赖

- Python 3.10 or newer; the recommended Conda environment name is `envPlot`.<br>Python 3.10 或更高版本，推荐 Conda 环境名为 `envPlot`。
- GMT and PyGMT for map and grid operations.<br>GMT 与 PyGMT，用于地图和网格操作。
- Ghostscript (`gs`) for PyGMT figure export and for Matplotlib PDF/EPS using OpenType CFF fonts such as the bundled TeX Gyre Heros.<br>PyGMT 导出图件以及 Matplotlib 使用 TeX Gyre Heros 等 OpenType CFF 字体导出 PDF/EPS 时，需要在 `PATH` 中可调用 Ghostscript（`gs`）。
- GDAL with `gdal_translate` available on `PATH`.<br>GDAL，并确保 `gdal_translate` 位于 `PATH`。
- Rasterio, PyProj, NumPy, Pandas, and Matplotlib for plot-ready raster/table input and engine-neutral scientific figures.<br>Rasterio、PyProj、NumPy、Pandas 和 Matplotlib，用于已准备栅格/表格输入及绘图引擎中立的科研图件。

### 4.2 Installation / 安装方法

```bash
# Create and activate the plotting environment.
# 创建并激活绘图环境。
conda create -n envPlot -c conda-forge \
  python=3.10 pygmt=0.10 gmt gdal rasterio pyproj numpy pandas h5py -y
conda activate envPlot

# Install the complete Visualization package and all plotting backends.
# 安装完整 Visualization 包及全部绘图后端。
python -m pip install -e '.[all]'
```

Analysis and Visualization remain separate environments. Analysis runs in
`envInSAR`; all plotting backends, including Matplotlib-only workflows, are
installed and executed in `envPlot`.

Analysis 与 Visualization 保持环境隔离：Analysis 在 `envInSAR` 中运行；包括
Matplotlib-only 工作流在内的所有绘图后端均安装并运行于 `envPlot`。

PyGMT `0.10.0` is the verified server version. Later compatible versions may be used after running the repository tests and both example workflows.

服务器已验证 PyGMT `0.10.0`；使用后续兼容版本时，应重新运行仓库测试和两个示例流程。

### 4.3 Environment Check / 环境自检

```bash
python -c "import pygmt, rasterio, pyproj, numpy, pandas; print('envPlot OK')"
gmt --version
gdal_translate --version
```

## 5. Quick Start / 快速开始

Select a workflow with `--config` and use `--dry-run` to check its inputs and
output path. Baseline configurations can select a named case with `--case`.

用 `--config` 指定所选工作流的配置，`--dry-run` 检查输入和输出路径。
基线图配置支持用 `--case` 选择命名配置段。

Paths inside a cfg file are resolved from the declared project context rather than the shell's current directory. An explicit `output_dir` remains authoritative; otherwise `project_root`, `project`, and `processing_root` derive `FIGURES/PUBLICATION/<WORKFLOW>`.

cfg 中的路径按声明的项目上下文解析，而不是终端当前目录；显式 `output_dir` 优先，否则由项目、case 和方法根自动生成 `FIGURES/PUBLICATION/<WORKFLOW>`。

Every workflow uses one explicit `--config` file. The cfg is the complete,
visible record of paths and plotting parameters; no second list-control syntax
is imposed by Visualization.

每个工作流使用一个明确的 `--config` 文件。cfg 完整、可见地记录路径和绘图
参数；Visualization 不再额外设置 list 控制语法。

Re-running a job is intentionally allowed. Existing destination figures are
replaced only after the new figure is complete, so users may edit parameters
and run the same cfg again without changing a run identifier.

工作流允许直接重复运行。新图完整生成后才会替换已有目标，因此修改参数后可以
继续使用同一个 cfg，无需改 run id。

### 5.1 Study Area And Data Footprints / 研究区与数据 Footprint

```bash
conda run -n envPlot geodesy-visualization study-area \
  --config config_examples/study_area/footprint.cfg
```

Add another image or product by copying a footprint section and changing its
identifier, data, pen, and label:

增加影像或产品时，只需复制一个 footprint section 并修改实例名、数据、画笔和标签：

```ini
[figure.plot.footprint.saocom]
data = data/saocom_footprint.kml
pen = 3p,green
label = SAOCOM image footprint
```

### 5.2 Deformation Map / 形变地图

```bash
conda run -n envPlot geodesy-visualization deformation-map \
  --config config_examples/deformation_map/deformation_map.cfg
```

### 5.3 Deformation Profiles / 形变剖面

```bash
conda run -n envPlot geodesy-visualization deformation-profile \
  --config config_examples/deformation_profile/deformation_profile.cfg
```

### 5.4 Spatial Time-Series Panels / 空间时序子图

```bash
conda run -n envPlot geodesy-visualization timeseries-map \
  --config config_examples/timeseries_map/timeseries_map.cfg
```

### 5.5 Deformation And Auxiliary Series / 形变与辅助时序

```bash
conda run -n envPlot geodesy-visualization timeseries-aux \
  --config config_examples/timeseries_aux/timeseries_aux.cfg
```

### 5.6 InSAR Baseline Plot / InSAR 基线绘图

Copy [the documented example cfg](config_examples/baseline_plot/baseline_plot.cfg) into the
research project's `config/visualization/` directory, set its project root,
manifest and `output_file` (legacy `output` remains accepted). MATLAB uses its
own `matlab_output`. If you keep `python_font_dir`, update it to the actual
single-family font directory or leave it blank to use the bundled default.
Then run the installed command from any directory.

将[已完整注释的配置示例](config_examples/baseline_plot/baseline_plot.cfg)复制到研究项目的
`config/visualization/` 目录，设置项目根目录、基线清单与 `output_file`
（兼容旧的 `output`）。MATLAB 仍使用独立的 `matlab_output`。将
`python_font_dir` 改为实际的单字体族目录，或留空使用内置默认字体。
之后可从任意目录执行：

```bash
/absolute/envPlot/bin/geodesy-visualization baseline_plot \
  --config /absolute/PROJECT/config/visualization/baseline_plot.cfg \
  --case ascending
```

Each example cfg documents every supported key, unit, valid choice, and output option. Unknown, duplicate, malformed, or inconsistent settings fail before plotting. Hex colors such as `#1f77b4` are accepted directly.

每个示例 cfg 均说明支持的配置键、单位、可选值和输出选项。未知、重复、格式错误或相互矛盾的参数会在绘图前报错；可直接使用 `#1f77b4` 等十六进制颜色。

When moving an example CFG, update paths to sample data and file-based CPT
palettes. Relative file paths are resolved from the new CFG directory.
GMT built-in palette names such as `vik` can be used directly.

移动示例 CFG 后，更新示例数据和 CPT 文件的路径。相对文件路径从新 CFG
所在目录解析，也可以直接使用 `vik` 等 GMT 内置色标名称。

## 6. Data And Output Behavior / 数据与输出行为

- Example text inputs use explicit, unit-bearing headers. Geographic point
  tables start with `lon lat`; auxiliary tables start with `date_yyyymmdd`;
  spatial time-series columns use
  `epoch_NNN_deformation_YYYYMMDD_mm` and are checked against
  `epoch_index date_yyyymmdd` in the dates table.<br>示例文本输入均使用包含单位的明确表头。地理点表以 `lon lat` 开头，辅助时序表以 `date_yyyymmdd` 开头；空间时序列使用 `epoch_NNN_deformation_YYYYMMDD_mm`，并与日期表中的 `epoch_index date_yyyymmdd` 逐列核对。
- Spatial time-series cfg files use `data_source=table` and
  `render_mode=scatter`. Processing products such as canonical HDF5 must be
  exported in `envInSAR` before plotting.<br>
  空间时序 cfg 使用 `data_source=table` 和 `render_mode=scatter`。canonical HDF5
  等处理产品必须先在 `envInSAR` 中导出，再进入绘图。
- The repository versions a spatially representative time-series example;
  full-resolution local tables remain ignored because GitHub rejects files
  larger than 100 MB.<br>仓库保存具有空间代表性的时序示例；完整分辨率本地表保持忽略，因为 GitHub 拒绝超过 100 MB 的单个文件。
- TIF conversion reads raster blocks instead of loading a complete scene into memory.<br>TIF 转换按栅格块读取，不将整景数据一次性载入内存。
- TXT point tables are scaled and passed to GMT in configurable chunks through `*_chunk_rows`.<br>TXT 点表按 `*_chunk_rows` 配置分块缩放并交给 GMT。
- Defsour, canonical HDF5, CRS reprojection, and scientific unit conversion belong to Geodesy-DataAdapter in `envInSAR`; Visualization rejects those processing responsibilities.<br>Defsour、canonical HDF5、CRS 重投影和科学单位转换属于 `envInSAR` 中的 Geodesy-DataAdapter；Visualization 不再承担这些处理职责。
- Pixel-wise raster arithmetic requires matching dimensions, transforms, and coordinate reference systems.<br>逐像元栅格运算要求尺寸、仿射变换和坐标参考系一致。
- Zero and nodata remain distinct; conversion occurs only through explicit cfg options such as `*_nan_to_zero`.<br>零值与 nodata 始终区分，仅通过 `*_nan_to_zero` 等显式配置执行转换。
- Grid scatter plots use temporary XYZ files instead of materializing a full Pandas DataFrame.<br>网格散点通过临时 XYZ 文件交给 GMT，不构造完整 Pandas DataFrame。
- Temporary products use unique names, and final grids or figures replace destinations only after success.<br>临时产品使用唯一名称，最终网格或图片仅在成功后替换目标文件。
- Set `vector_formats` to `pdf`, `eps`, or `pdf,eps` to save same-stem companions alongside each figure. Use `[figure.savefig]` for study area, `[defaults]` or a case section for baseline, and the top-level setting for other workflows. A blank or omitted value disables companions. All Python plotting commands accept `--vector-formats pdf,eps` or `--vector-formats ""` to override the CFG. The MATLAB baseline reads the same CFG setting. Raster inputs such as DEMs remain embedded images.<br>将 `vector_formats` 设为 `pdf`、`eps` 或 `pdf,eps`，可在每张图的同目录生成同名矢量文件。研究区图在 `[figure.savefig]` 设置，基线图在 `[defaults]` 或对应案例节设置，其余工作流在 CFG 顶层设置。留空或省略时关闭伴随输出。所有 Python 出图命令均可用 `--vector-formats pdf,eps` 或 `--vector-formats ""` 覆盖 CFG。MATLAB 基线图读取同一项配置。DEM 等栅格输入在矢量文件中仍以嵌入图像保存。
- Display limits such as `defo_bar_min` and `defo_bar_max` control color mapping without altering source values.<br>`defo_bar_min` 和 `defo_bar_max` 等显示范围只控制颜色映射，不修改源数据。
- Baseline figures consume only a completed schema-1 manifest and its relative network table.<br>基线图仅读取已完成的 schema-1 清单及其相对网络表。

## 7. Verification And Development / 验证与开发

### 7.1 Automated Checks / 自动检查

```bash
python -m compileall -q src/geodesy_visualization lib
python -m unittest discover -s tests -v
git diff --check
```

Changes to shared plotting, geospatial, or I/O behavior must also run both example workflows and inspect at least one generated map and profile figure.

修改公共绘图、地理处理或 I/O 行为后，还必须运行两个示例流程，并检查至少一张地图和一张剖面图。

### 7.2 Development Rules / 开发规则

- Read [AGENTS.md](AGENTS.md) before adding or changing code.<br>新增或修改代码前阅读上述编码基线。
- Follow [engineering_rules.md](docs/development/engineering_rules.md) for module ownership, memory, output, and cache behavior.<br>模块职责、内存、输出和缓存行为遵循上述工程规则。
- Follow [python_rules.md](docs/development/python_rules.md) for module documentation and Python interfaces.<br>模块说明和 Python 接口遵循上述 Python 规则。
- Do not add region-specific benchmark files; measure performance with representative task data when needed.<br>不新增与特定研究区绑定的 benchmark；需要时使用当前任务代表性数据测量性能。

### 7.3 Author / 作者

- Yilun Tan · SIGM@3D Laboratory, School of Geosciences and Info-Physics, Central South University.<br>谭逸伦 · 中南大学地球科学与信息物理学院 SIGM@3D 实验室。
- Email: `csuyiluntan@gmail.com`, `yiluntancsu@qq.com`.<br>邮箱：同上。

## 8. Security / 安全说明

Do not commit credentials, private absolute paths, or confidential project data in cfg files, documentation, or examples. Rotate credentials and clean repository history immediately if a secret is exposed.

不得在 cfg、文档或示例中提交凭据、私有绝对路径或保密工程数据；若发生泄露，应立即更换凭据并清理仓库历史。

## 9. License Notice / 许可说明

No repository-wide license file is currently provided. Third-party dependencies and example datasets remain subject to their respective terms; obtain permission before redistributing repository code or data.

当前仓库尚未提供统一许可证文件。第三方依赖和示例数据遵循各自条款；重新分发仓库代码或数据前应取得许可。
