# 数据字典：`rebuilt-data-v1`

## 1. 单位与通用标识

| 字段/量 | 单位或含义 |
|---|---|
| `case_id` | 原始工况文件名，不含 `.txt` |
| `sensor_id` | `D1_CH1_S1` 形式的通道点标识 |
| `channel` | `D1_CH1`、`D2_CH4` 等解调仪通道 |
| `sensor_string` | SAL1、SAT1、SSL1、SST、SAL2、SAT2、SSL2 或 Temperature |
| `point_index` | 传感器串内点序号，从1开始 |
| 波长 | nm |
| 坐标 | 发布CSV中采用cm；原始空间模型证据可包含m，字段名会明确标注 |
| 质量标签 | kg |
| 力 | N，按论文 `g=9.8 m/s²` 换算 |
| 时间 | 原始TXT中的本地采集时间；相对时长为s |

缺失坐标或数值保持为空，不以0替代。温度参考点没有结构空间坐标。

## 2. `mapping/`

### `channel_mapping_accepted.csv`

一行一个物理解调仪通道，共8行。

- `selected_sensor_string`、`selected_layer`、`selected_direction`：已验收串名、层位和方向。
- `physical_point_count`：实际用于结构映射的点数；温度通道为1。
- `documented_raw_peak_count`：说明图中的原始峰数；D2_CH1 为9，物理点为8。
- `binding_rule`：TXT峰与物理点的绑定规则。
- `evidence`、`status`：证据文件与确认状态。

### `sensor_mapping_accepted.csv`

一行一个通道点，共51行：50个结构点和1个温度参考点。

- `sensor_id`、`channel`、`point_index`：唯一点级标识。
- `sensor_string`、`layer`、`direction`：采用映射A。
- `x_cm`、`y_cm`、`z_cm`：accepted 空间坐标。
- `binding_rule`：默认按通道及 PointIndex；D2_CH1 取前8个。
- `extra_peak_policy`：额外峰的保留与警告规则。
- `evidence`：映射证据来源。

### `sensor_point_coordinates_accepted.csv`

只包含50个结构测点。`fig2_search_label` 是用于和用户图2核对的 `PointIndex(x,y)` 标签，`fig2_ocr_coordinate_match=True` 表示与图中标签匹配。

### `sensor_string_geometry.csv`

记录每条串的起止坐标、点数、方向、实际间距、埋深和是否位于声明模型范围内。几何来自空间模型并与用户图核对，不表示独立施工测量。

### `original_excel_cells.csv`

原始 Excel 的非空单元格、工作表、单元格位置、内容及工作簿时间信息，用于追溯映射A。

## 3. `load_cases/load_cases_accepted.csv`

一行一个加载工况，共22行。

- `mass_label_kg`：文件名中的质量标签。
- `load_type`：`SingleCenter`、`SingleEccentric`、`LongitudinalLine`、`DualSymmetric`、`DualAsymmetric`。
- `n_load_points`：1或2。
- `mass_label_semantics`：双点为 `PER_POINT_MASS_LABEL`。
- `accepted_p1_x_cm`、`accepted_p1_y_cm`：第一个 accepted 荷载点。
- `accepted_p2_x_cm`、`accepted_p2_y_cm`：第二个荷载点；单点工况为空。
- `force_per_point_N`：每个加载点的等效力。
- `total_load_force_N`：该工况各点力之和。
- `force_conversion_g_m_s2`：固定为9.8。
- `coordinate_status`：来源一致、论文裁决或用户确认。
- `coordinate_resolution_evidence`、`mass_resolution_evidence`：裁决证据。
- `demod1_sha256`、`demod2_sha256`：对应原始TXT的内容哈希。

## 4. `quality/`

### `raw_txt_file_audit.csv`

一行一个原始TXT，共50行。包含文件哈希、文件头日期、实际首末数据时间、时长、有效行数、解析异常、采样间隔、时间间隙、采样率和解调仪配置。

### `demodulator_config_summary.csv`

按 Demod1、Demod2 及加载/无荷载类型汇总序列号、IP、硬件采样率、保存间隔、实际采样率、记录时长和期望峰数。

### `channel_integrity.csv`

一行一个“文件×通道”，共200行。包含期望峰数、实际计数分布、符合率、计数跳变、非有限值、波长范围、通道内顺序下降行数和峰值绑定状态。

### `data_integrity_summary.csv`

按解调仪及记录类型汇总有效行、解析异常、时间戳异常、时间间隙和可变峰计数。

### `peak_count_change_events.csv`

每次通道峰数变化一行，共37,328行。`count_before`、`count_after` 和 `time_offset_s` 描述变化过程，不表示删除了其他行。

### `peak_count_wavelength_sets.csv`

每个“文件×通道×峰数”首次出现时的完整原始波长集合及行号，保留文件顺序。

### `d2_ch1_extra_peak_preservation.csv`

每个 D2_CH1 计数状态样本的前8峰绑定值、额外峰原值、审核标记和绑定规则。`raw_values_modified=False`。

### `collection_warnings.csv`

采样间隙、可变峰和共享IP等需在后续阶段继续处理的警告。警告不等于数据被排除。

## 5. `audit/`

- `S0_REPORT.md`：完整中文 S0 报告。
- `S0_stage_validation.csv`：技术与科学验收检查。
- `validation_status.json`：S0 验收状态。
- `source_repository_versions.csv`：源仓库提交、分支和完整性。
- `history_version_diff.csv`：历史分支文件差异。
- `historical_mapping_conflicts.csv`：映射A/B历史差异与最终A选择。
- `historical_load_coordinate_conflicts.csv`：荷载坐标历史差异与裁决。
- `historical_method_risks.csv`：不得直接沿用的历史处理方法。
- `question_resolution.csv`：原开放问题、证据和剩余下游事项。
- `figure_index.csv`、`figures/`：7组S0图件的索引及PNG/PDF文件。
- `external_evidence.json`、`external_evidence_validation.json`：论文、用户图和用户确认的机器可读证据。

`audit/` 中的历史冲突用于追溯，不是当前 accepted 数据定义。

## 6. `references/`

- `symmetry-18-01324.pdf`：DOI `10.3390/sym18081324` 的论文。
- `user_supplied/fig1_raw_data.png`：原始TXT格式说明。
- `user_supplied/fig2_sensor_positions.png`：50个结构测点位置。
- `user_supplied/fig3_channel_mapping.png`：映射A、通道点数和D2_CH1前8峰规则。
- `user_supplied/manifest.json`：用户原图的含义和SHA-256。

## 7. `file_inventory.csv` 与 `release_manifest.json`

`file_inventory.csv` 给出发布文件的相对路径、字节数和SHA-256。为避免递归哈希，清单不包含自身及 `release_manifest.json`。

`release_manifest.json` 记录版本范围、源提交、数据规模、已确认定义、已知警告和 `file_inventory.csv` 的SHA-256。

## 8. 明确不提供的派生量

本版不包含重新计算的微应变、温度补偿响应、相对挠度、二维高斯场、EI/k/Lc 或神经网络训练表。上述量需要在后续相应阶段生成并独立验收。
