# Course_R2G · 基于 R2G 的电路时序图构建与数据质量分析

本目录提供一套从 OpenROAD/OpenSTA 文件生成四阶段异构图的课程示例。当前包含一个可以直接运行完整流程的演示电路，以及三个仅提供输入文件的候选电路。

默认任务是：使用 CTS 阶段可获得的拓扑、几何、工艺和约束信息，预测 Route 阶段的四通道时序值。四个通道固定为：

```text
early_rise, early_fall, late_rise, late_fall
```

## 1. 当前样例状态

| 电路 | OpenROAD 输入 | OpenSTA 输入 | Config | 已生成输出 | 可直接运行 |
|---|---:|---:|---:|---:|---:|
| `C01203__array_multiplier__ignitertl__nangate45__p2` | ✓ | ✓ | ✓ | ✓ | ✓ |
| `C00756__snix_video_alt_pattern_gen__verilaxi__nangate45__p2` | ✓ | ✓ | — | — | — |
| `C01518__RCFilter__boostdsp__nangate45__p2` | ✓ | ✓ | — | — | — |
| `C03027__jtcps15_qsnd_cen__jtcps1__nangate45__p2` | ✓ | ✓ | — | — | — |

后三个电路目前只作为输入数据提供，不会被 `run_pipeline.py --all` 自动处理。若要生成它们的图，需要先参考现有 `C01203` 配置创建对应的 JSON 配置文件。

## 2. 目录结构

```text
course_r2g_timing/
├── inputs/
│   ├── openroad/<sample>/       # 网表、四阶段 DEF、SPEF、SDC 等
│   ├── opensta/<sample>/        # Pin Timing、SDF、四通道路径报告等
│   ├── technology/nangate45/    # Liberty 与 LEF
│   └── encode_map.csv
├── configs/
│   └── C01203...json            # 当前唯一可直接运行的配置
├── run_pipeline.py              # 完整流程入口
├── r2g/
│   ├── 01_build_base_graph.py
│   ├── 02_extract_features.py
│   ├── 03_extract_labels.py
│   ├── 04_assemble_heterograph.py
│   ├── 05_build_stage_snapshots.py
│   ├── 06_add_sta_timing_graph.py
│   ├── cts_sta_feature_helpers.py
│   ├── sta_arc_features.py
│   ├── sta_slew_quality.py
│   ├── checks/                  # 四阶段、时序弧和 CTS 特征验证
│   └── OpenSTA/                 # 可选的时序报告重新导出工具
├── checks/
│   ├── analyze_graph.py         # 图结构、特征、标签和路径覆盖率分析
│   ├── entity_alignment.py      # 名称冲突及 CTS/Route 实体对齐
│   ├── check_training_boundary.py
│   └── test_portable_layout.py
├── outputs/
│   └── C01203.../v01/          # 当前完整演示输出
├── gnn/
│   ├── data.py
│   ├── model.py
│   └── train.py
├── reference_layouts/           # C01203 文件布局参考
└── requirements.txt
```

## 3. 输入文件说明

每个电路的 OpenROAD 输入目录包含：

| 文件 | 作用 |
|---|---|
| `1_2_yosys.v` | 综合后的逻辑网表 |
| `2_floorplan.def` | Floorplan 阶段物理状态 |
| `3_place.def` | Placement 阶段物理状态 |
| `4_cts.def` | CTS 阶段物理状态和模型输入来源 |
| `5_route.def` | Route 阶段物理结果和标签来源 |
| `6_final.spef` | 布线后寄生参数 |
| `constraint.sdc` | 原始时序约束 |
| `feature_source_constraints.sdc` | 可解析的约束特征副本 |
| `config.mk`、`result.json` | OpenROAD 流程元数据 |

每个 OpenSTA 输入目录包含：

| 文件 | 作用 |
|---|---|
| `pin_timing.rpt` | 节点 Arrival、Required、Slack 和 Slew |
| `timing.sdf` | Cell/Net Delay 标签 |
| `paths_early/late_rise/fall.rpt` | 四通道代表性时序路径 |
| `paths_max.rpt`、`paths_min.rpt` | 兼容旧格式的最大/最小路径报告 |
| `route_netlist.v` | OpenSTA 使用的 Route 网表 |
| `timing_source_manifest*.json` | 报告输入、输出哈希及来源证明 |
| `engine_regression.json` | OpenSTA Slew 引擎回归结果 |

`timing_source_manifest.original.json` 是经过路径脱敏的来源记录，保留了时序报告的原始哈希和引擎回归结果。请保留该文件及 `relocation.json`，流水线会据此校验输入并生成 `timing_source_manifest.json`。示例输出中的 `${COURSE_ROOT}` 表示项目根目录，其他来源路径占位符仅用于记录，无需配置环境变量。

## 4. 环境准备

建议在项目目录中建立独立虚拟环境：

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

主要 Python 依赖：

- PyTorch
- PyTorch Geometric
- NumPy
- SciPy
- Matplotlib

完整转图需要系统中可以执行 `yosys`。只有在使用 `--export-reports` 重新生成 OpenSTA 报告时，才需要 OpenROAD 和可运行的 OpenSTA 引擎。

`.venv/` 是本机环境，不应提交到 GitHub；其他用户应通过 `requirements.txt` 重建环境。

## 5. 运行完整演示

在本目录执行：

```sh
.venv/bin/python run_pipeline.py
```

默认配置为：

```text
configs/C01203__array_multiplier__ignitertl__nangate45__p2.json
```

也可以显式指定：

```sh
.venv/bin/python run_pipeline.py \
  --config configs/C01203__array_multiplier__ignitertl__nangate45__p2.json
```

`--all` 会处理 `configs/` 中的全部 JSON。当前只有一个配置，因此它与默认命令处理相同的电路：

```sh
.venv/bin/python run_pipeline.py --all
```

流水线依次执行：

```text
综合网表
  ↓
01 基础逻辑图
  ↓
02 四阶段特征
  ↓
03 Route/Post-Route 标签
  ↓
04 PyG 异构图组装
  ↓
05 阶段变化快照
  ↓
06 STA 节点、时序弧和路径关联
  ↓
验证与统计分析
```

调试时可以只运行指定步骤，但依赖的前序产物必须已经存在：

```sh
.venv/bin/python run_pipeline.py --steps 6
```

## 6. 输出内容

当前完整演示输出位于：

```text
outputs/C01203__array_multiplier__ignitertl__nangate45__p2/v01/
```

主要内容：

```text
v01/
├── base_graph/base_graph.pt
├── labels/
│   ├── pin_timing.csv
│   ├── iopin_timing.csv
│   ├── timing_paths.csv
│   ├── timing_v6/
│   └── rc_raw_from_spef/
├── snapshots/
├── stages/
│   ├── floorplan/heterograph.pt
│   ├── placement/heterograph.pt
│   ├── cts/heterograph.pt
│   └── route/heterograph.pt
├── analysis/
│   ├── summary.json
│   ├── feature_statistics.csv
│   ├── label_statistics.csv
│   ├── entity_alignment.json
│   └── net_delay_coverage.png
├── four_stage.validation.json
├── timing_v6.validation.json
├── cts_sta_nodes.validation.json
└── generation_provenance.json
```

## 7. 图和标签约定

- 四通道顺序固定为 `early_rise, early_fall, late_rise, late_fall`。
- `sta_pin`、`sta_port` 节点包含时序节点特征和监督标签。
- `cell_arc`、`net_arc` 边包含 CTS 可用特征与 Route 延时标签。
- 节点使用 `x_valid_mask` 和 `y_valid_mask` 表示字段是否有效。
- 边使用 `edge_attr_valid_mask` 和 `edge_y_mask` 表示字段是否有效。
- `arc_id` 是图内唯一时序弧编号。
- `path_id` 及路径内顺序只用于路径关联，不作为默认预测特征。
- CTS 几何距离和 HPWL 是估计特征，不等同于 Route 实际线长。
- Route 图只提供监督标签；默认 GNN 输入不使用 Route 真值、Route 新增边或 Route 坐标。

## 8. 检查与分析

完整流水线会自动运行三项核心验证和图分析。也可以单独运行分析：

```sh
.venv/bin/python checks/analyze_graph.py \
  --config outputs/C01203__array_multiplier__ignitertl__nangate45__p2/v01/fixed_timing.effective_config.json
```

训练输入边界检查：

```sh
.venv/bin/python checks/check_training_boundary.py
```

该检查验证修改 Route 特征、删除 Route 边或扰动监督标签不会改变 CTS 输入和模型前向结果。

独立目录可移植性测试：

```sh
.venv/bin/python checks/test_portable_layout.py
```

它会把必要文件复制到临时目录，并重新运行 `C01203` 完整转图流程。

## 9. GNN 示例代码

`gnn/` 保留了一个简单的关系感知 GNN 基线：

- `data.py`：从 CTS 信息重建模型输入，并对齐 Route 标签。
- `model.py`：节点/边编码、关系消息传递和四通道预测头。
- `train.py`：标准化、masked MSE、训练、验证和测试。

模型支持：

```text
net_delay, cell_delay, arrival, required, slack, slew
```

当前目录没有训练 manifest，也没有现成训练结果；只有一个电路具有完整 config 和输出，因此不能直接进行合理的 train/valid/test 跨电路评估。若要训练，需要先为至少三个独立电路生成完整图，并提供对应的数据集 manifest。

## 10. 可选：重新导出 OpenSTA 报告

现有输入已经包含可用的 OpenSTA 报告，普通转图无需重新导出。仓库不包含预编译的 OpenSTA 可执行文件。需要重新导出时，请先使用 `r2g/OpenSTA/tools/` 下的源码归档和 `slew_fix.patch` 编译引擎，将可执行文件放在 `engine_info.json` 中 `binary` 指定的位置，然后运行以下命令。

```sh
.venv/bin/python run_pipeline.py \
  --config configs/C01203__array_multiplier__ignitertl__nangate45__p2.json \
  --output-root outputs_reexport \
  --export-reports
```

该操作需要本机具备 OpenROAD，以及与当前系统兼容的 OpenSTA 可执行文件。

## 11. 上传 GitHub 前

建议忽略以下本机或缓存内容：

```gitignore
.venv/
**/__pycache__/
*.py[cod]
.pytest_cache/
```

项目输入和输出中包含来源清单及路径元数据。公开仓库前，应再次检查是否包含不希望公开的本地绝对路径。
