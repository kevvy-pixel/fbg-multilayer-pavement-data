# S0 原始数据审计与空间映射核查报告

> **阶段状态：PASS**  
> 全部坐标、通道映射、峰值绑定和荷载定义均已由论文、用户证据图及用户明确确认解决；S0 通过科学验收，但未自动进入 S1。

## 1. 本阶段实验目的

本阶段回答四个问题：原始文件是否完整且可追溯；两台解调仪的通道、峰值和空间点是否能唯一对应；荷载坐标和质量标签是否唯一；历史版本中的哪些处理不能进入新版数据链。审计只读取、解析和比较，不修改观测值，不用响应幅值反推接线或荷载位置。

## 2. 输入数据及数据版本

| 来源 | 固定提交 | 用途 |
|---|---|---|
| 数据 `main` | `0b3d1ee18791d7a23f7b49b8f8d5452cd21ee5c1` | 50 个 TXT、Excel、空间模型、当前整理表 |
| 数据历史 `7af2480` | `7af24802ffbb90ad6791a9fbb325eda446022217` | 历史原始 TXT、基线、几何与响应结果对照 |
| 数据 `codex/corrected-data-v2` | `0a33fcac9534f24cb0665db6eb1536d0d153ca15` | 映射 B、修正响应和历史处理方法对照 |
| 建模 `main` | `17a78be9d0c6ab13fc428dee221c4ee35e276735` | 六个 MATLAB 主脚本、基线程序、历史图件方法 |
| 建模 `codex/corrected-data-pipeline` | `9a725fa87d4a94a7f056dda0938e9fd50aeb28d7` | 修正分支输入约定和后续实验记录 |
| Symmetry 论文 | DOI `10.3390/sym18081324`，第7页 | 双点坐标、每点25 kg及总荷载定义 |
| 用户图1/图2/图3 | 原图及 SHA-256 见 `T0-26` | TXT动态分段、50个测点坐标、映射A及D2_CH1前8峰规则 |

- 原始加载记录：44 个，即 22 工况 × 2 台解调仪；无荷载记录：6 个。
- 全量解析有效数据行：1,045,718；不可解析数据行：0；峰值个数与值数量不一致行：0；非有限波长值：0。
- 空间模型声明：1.20 m × 0.50 m × 0.30 m；层界面 z=-0.08/-0.12 m；沥青/土层传感器 z=-0.04/-0.17 m；原点为顶面左下角，z 向下为负。这些是**模型声明**，不是独立安装测量证明。
- 运行环境：Python `3.12.3`，NumPy `2.5.5`，pandas `3.1.2`，Matplotlib `3.11.2`，openpyxl `3.1.5`。完整记录见 `config/environment.json`。

## 3. 方法原理与数学公式

### 3.1 文件和采样审计

逐行解析时间戳、4 个通道计数 `n_c` 和后续波长值。只有满足

\[
N_{\mathrm{values}}=\sum_{c=1}^4 n_c
\]

的行才计入有效数据行，原始终止行、缺失和非有限值均单独计数。采样率使用未平滑时间戳计算：

\[
\widetilde{\Delta t}=\operatorname{median}(t_{i+1}-t_i),\qquad f_s=1/\widetilde{\Delta t}.
\]

通道期望峰数符合率为 `n_rows_expected_count / n_rows`。另记录所有计数跳变和每种计数首次出现时的原始波长集合，不在这里执行峰值插值或点位修复。

### 3.2 坐标一致性

对同一来源 A/B 的荷载点计算 `Δx=x_B-x_A`、`Δy=y_B-y_A`，容差为 1e-06 cm。空间模型、当前响应表、CorrectedData_v2 和历史 MATLAB 分别保存。论文第7页明确采用空间模型的双点坐标，因此双点冲突据此裁决；论文未定义的单点偏心仍不生成选定坐标。

### 3.3 映射与外部证据边界

映射 A 来自原始 Excel，映射 B 来自历史基线表和 CorrectedData_v2。派生波长表不作为独立裁决证据。新增用户图3直接给出通道—串—测点数关系，与 Excel 的映射 A 一致，因此选定 A；用户图2逐点确认 PointIndex 和坐标。历史 B 及冲突明细继续保留，不改写历史结果。

### 3.4 历史内容对照

使用 Git blob 哈希比较当前 `raw_data` 与历史 `Demod*` 文件，使用 SHA-256 检查当前文件和完全重复记录。哈希一致仅证明数字内容一致，不证明试验标签或物理映射正确。

### 3.5 双点力和峰值绑定规则

论文以 `g≈9.8 m/s²` 将每点25 kg换算为约245 N、两点合计约490 N。因此双点文件名质量按每点质量解释：`F_each=9.8·m_label`、`F_total=2·F_each`。25 kg由论文直接给出，其他双点标签按用户确认的同源命名规则扩展。

用户图1确认按当行通道计数动态分段，图2确认测点顺序与坐标，图3规定 D2_CH1 取前8个并跳过第9个。对实际10/11峰记录，下游仍只绑定前8个，额外峰写入 `T0-24` 并标记 WARN；不修改原始TXT，也不把额外峰当作静默删除。

## 4. 实验代码、参数及配置

- 一键入口：`code/run_all.py`。
- 审计：`code/s0_audit.py`；公共解析：`code/s0_common.py`；外部证据裁决：`code/s0_external_evidence.py`；绘图：`code/s0_figures.py`；报告：`code/s0_report.py`；验证：`code/s0_validate.py`；可选OCR重提取：`code/s0_ocr_extract.py`（默认流程只读冻结OCR结果）。
- 参数：`config/audit_config.json`，包括固定 refs、期望峰数、空间模型声明、历史荷载坐标和容差；论文和用户图定义见 `config/external_evidence.json`，OCR冻结结果见 `config/ocr/`。
- 环境：`config/environment.json`；执行日志：`logs/s0_run.log`；输出哈希：`tables/T0-19_output_manifest.csv`。
- 路径均从项目相对位置解析；源仓库保持只读。早期草稿保存在 `_history/S0_Data_Audit_pre_rebuild_20261229/`，引入论文和用户图之前的版本保存在 `_history/S0_Data_Audit_pre_user_images_20261229/`。

## 5. 实验结果与图表

### 5.1 核心结果表

| 表 | 内容 | 实际结果 |
|---|---|---|
| `T0-01_repository_versions.csv` | 仓库、分支、提交、浅克隆和工作区状态 | 两仓库均已获取完整历史 |
| `T0-02_file_inventory.csv`、`T0-02b_...` | 当前文件哈希及声明清单对照 | 未解释尺寸差异 0 个；清单未列自身属于 `ONLY_ON_DISK` |
| `T0-03_raw_txt_file_audit.csv` | 文件头、起止时间、采样、时长、完整性 | 50 个记录，1,045,718 有效行 |
| `T0-03b_demodulator_config_summary.csv` | 两台设备的序列号、IP、采样设置、时长和期望峰数 | 加载/无荷载分组记录，IP 相同而序列号不同 |
| `T0-04_channel_integrity.csv` | 200 个文件—通道组合计数与波长范围 | 24 个组合存在非期望计数 |
| `T0-05_excel_cells.csv` | Excel 原始非空单元格 | 两个工作表，直接提取串名/层位/方向 |
| `T0-06_sensor_mapping_unified.csv` | 51 个通道点序号的 A/B 交叉表及最终选择 | 用户图3选择A；42 行历史冲突保留 |
| `T0-06b_sensor_mapping_conflicts.csv` | 历史冲突点级明细与裁决状态 | 42 行，均标记为历史冲突已裁决 |
| `T0-06c_mapping_channel_conflicts.csv` | 通道级映射对照与选择 | 6 个历史冲突通道，均选择A |
| `T0-07_sensor_string_geometry.csv` | 7 串、50 个结构点的间距/方向/埋深 | 50 mm 间距检查：True |
| `T0-08_load_case_unified.csv` | 22 工况、四种来源坐标、选定坐标和力值 | 8 个双点工况由论文解决；0 个单点偏心工况未决；双点按每点质量计 |
| `T0-08b_load_coordinate_conflicts.csv` | 空间模型对三个其他来源的逐点历史冲突及裁决 | 51 条来源比较；全部历史比较保留，所有冲突均已裁决 |
| `T0-09_load_event_audit.csv` | 44 个文件的历史事件表元数据对照 | 加载时刻与窗口不在 S0 擅自验收，留待 S2 |
| `T0-12_history_version_diff.csv`、`T0-12b/c/d_...` | 历史文件、原始哈希、方法风险 | 44 个加载 TXT 与历史内容一致：True；6 个无荷载 TXT 跨仓库一致：True |
| `T0-13_open_questions.csv` | 物理定义和参数问题 | 8 项，其中 0 项阻断 S0 |
| `T0-14_peak_count_change_events.csv`、`T0-14b_...` | 计数跳变及首次原始波长集合 | 加载 D2_CH1 共 37180 次，无荷载 D2_CH1 共 148 次 |
| `T0-15_duplicate_raw_content_groups.csv` | 完全重复原始文件 | 0 组 |
| `T0-16_data_integrity_summary.csv` | 按解调仪/记录类型汇总 | 保留所有异常，不删除 |
| `T0-17_figure_index.csv` | 绘图目的、输入和文件索引 | 7 组 PNG/PDF |
| `T0-21_user_confirmed_channel_mapping.csv` | 用户图3确认的8通道映射 | 采用A；D2_CH1物理8点、原始说明9峰取前8 |
| `T0-22_user_confirmed_point_coordinates.csv` | 用户图2与空间模型逐点对照 | 50/50 点匹配 |
| `T0-23_original_four_question_resolution.csv` | 原Q01–Q04裁决汇总 | Q01–Q04全部解决 |
| `T0-24_d2_ch1_extra_peak_preservation.csv` | D2_CH1前8峰绑定及额外峰保留 | 58 个计数状态样本；29 个为10/11峰警告样本 |
| `T0-25_user_image_ocr_evidence.csv`、`T0-26_...` | OCR文字框、置信度和证据文件哈希 | 原图、OCR及交叉核验均可追溯 |
| `T0-18_stage_validation.csv` | 技术和科学验收检查 | 由最终验证步骤生成 |

### 5.2 主要图像及其含义

### `F0-1_pavement_3d_sensor_layout`

![F0-1_pavement_3d_sensor_layout](figures/F0-1_pavement_3d_sensor_layout.png)
- 文件：`figures/F0-1_pavement_3d_sensor_layout.png`、`figures/F0-1_pavement_3d_sensor_layout.pdf`。
- 研究目的：核查三层结构、传感器埋深和坐标轴方向；只表示空间模型声明的几何，不用于裁决通道接线。
- 绘图输入：`spatial_model/all_fbg_points_coordinates.csv; audit_config.json`；脚本：`code/s0_figures.py`。

### `F0-2_sensor_top_view`

![F0-2_sensor_top_view](figures/F0-2_sensor_top_view.png)
- 文件：`figures/F0-2_sensor_top_view.png`、`figures/F0-2_sensor_top_view.pdf`。
- 研究目的：核查俯视布点、50 mm 间距和串内 PointIndex；50 个坐标已与用户图2逐点核对。
- 绘图输入：`spatial_model/all_fbg_points_coordinates.csv; T0-22_user_confirmed_point_coordinates.csv`；脚本：`code/s0_figures.py`。

### `F0-3_load_positions_by_case`

![F0-3_load_positions_by_case](figures/F0-3_load_positions_by_case.png)
- 文件：`figures/F0-3_load_positions_by_case.png`、`figures/F0-3_load_positions_by_case.pdf`。
- 研究目的：保留历史坐标差异；双点采用论文坐标，单点偏心已由用户确认。
- 绘图输入：`T0-08_load_case_unified.csv; paper page 7; user coordinate confirmation`；脚本：`code/s0_figures.py`。

### `F0-4_data_integrity_heatmap`

![F0-4_data_integrity_heatmap](figures/F0-4_data_integrity_heatmap.png)
- 文件：`figures/F0-4_data_integrity_heatmap.png`、`figures/F0-4_data_integrity_heatmap.pdf`。
- 研究目的：定位全部 50 个记录中期望峰数比例和计数跳变，红色/高跳变区域必须进入后续跟踪审计。
- 绘图输入：`T0-03_raw_txt_file_audit.csv; T0-04_channel_integrity.csv`；脚本：`code/s0_figures.py`。

### `F0-5_channel_mapping_conflicts`

![F0-5_channel_mapping_conflicts](figures/F0-5_channel_mapping_conflicts.png)
- 文件：`figures/F0-5_channel_mapping_conflicts.png`、`figures/F0-5_channel_mapping_conflicts.pdf`。
- 研究目的：保留 6 个通道的历史 A/B 差异，并标明用户图3已确认采用映射 A。
- 绘图输入：`T0-06c_mapping_channel_conflicts.csv; user fig3`；脚本：`code/s0_figures.py`。

### `F0-6_load_coordinate_conflicts`

![F0-6_load_coordinate_conflicts](figures/F0-6_load_coordinate_conflicts.png)
- 文件：`figures/F0-6_load_coordinate_conflicts.png`、`figures/F0-6_load_coordinate_conflicts.pdf`。
- 研究目的：显示历史坐标差和当前裁决状态；全部工况均已确认。
- 绘图输入：`T0-08_load_case_unified.csv; T0-08b_load_coordinate_conflicts.csv`；脚本：`code/s0_figures.py`。

### `F0-7_peak_count_instability`

![F0-7_peak_count_instability](figures/F0-7_peak_count_instability.png)
- 文件：`figures/F0-7_peak_count_instability.png`、`figures/F0-7_peak_count_instability.pdf`。
- 研究目的：量化 D2_CH1 的 8–11 峰组成和跳变次数；按用户图3取前8个，额外峰全部保留并警告。
- 绘图输入：`T0-04_channel_integrity.csv; T0-24_d2_ch1_extra_peak_preservation.csv`；脚本：`code/s0_figures.py`。


## 6. 结果分析

### 6.1 原始记录与采样

- 44 个加载 TXT 与 2026-07-27 历史提交中的对应文件 Git blob 全部一致，说明“重新整理”没有改写出另一套加载观测；当前 main 新增/整理的是映射、基线和派生表。
- 6 个无荷载 TXT 在数据仓库与建模仓库中内容一致；原始文件没有完全重复组。
- 加载记录实测采样率范围为 30.303030–30.303030 Hz；全文件头声明/实测采样率最大相对差为 0.000000%。文件头日期与首条数据最大时间差为 383.515 s，因此后续必须使用实际数据时间戳，而不是只用文件头日期。
- 解调仪配置分组为：Demod1/loaded_case: S/N=HIAH5Z, IP=10.0.0.55, HW=5000 Hz, SaveInterval=165, 实测采样率=30.303030–30.303030 Hz, 时长=599.946–599.993 s；Demod2/loaded_case: S/N=HIAH62, IP=10.0.0.55, HW=1000 Hz, SaveInterval=33, 实测采样率=30.303030–30.303030 Hz, 时长=599.965–599.999 s；demo1/no_load: S/N=HIAH5Z, IP=10.0.0.55, HW=5000 Hz, SaveInterval=5000, 实测采样率=1.000000–1.000000 Hz, 时长=834.987–85400.403 s；demo2/no_load: S/N=HIAH62, IP=10.0.0.55, HW=1000 Hz, SaveInterval=33;1000, 实测采样率=1.000000–30.303030 Hz, 时长=2650.966–2685.440 s。两台设备序列号不同，但文件头 IP 均为 `10.0.0.55`，后续关联必须使用文件夹和序列号，不能只靠 IP。
- 时间戳非单调 0 处，重复时间戳 0 处。发现 2 个大于两倍中位采样间隔的间隙：Demod1/50kg单点中心加载.txt（1 次，最大间隔 2.165 s）；Demod2/50kg单点中心加载.txt（1 次，最大间隔 2.116 s）。这些间隙及异常计数全部保留，不作为自动剔除理由。

### 6.2 映射与空间几何

最新 Excel 与用户图3均支持 A，历史基线和 CorrectedData_v2 支持 B。A/B 在 D1_CH1、D1_CH2、D1_CH3、D1_CH4、D2_CH1、D2_CH2 共 6 个通道存在历史冲突，D2_CH3 与温度通道一致。用户图3是直接通道对应证据，因此下游唯一选择 A；历史 B 和 42 行点级差异继续保留。

7 条物理串的空间坐标和 50 mm 间距一致。用户图2覆盖全部50个结构点，逐点规范化 OCR 标签与空间模型坐标全部匹配；图1和用户说明确认 TXT 先按当行通道计数分段，再按串内点序对应。全扫描中波长文件顺序下降行数为 0。因此 `T0-06` 现在同时保存历史 A/B 和已确认的 A 选定坐标。

### 6.3 荷载定义

论文第7页 §2.3/Table 3 明确给出双点对称 `(60,15)/(60,35)` cm、双点不对称 `(40,15)/(80,35)` cm，与空间模型一致。因此5个双点对称和3个双点不对称工况均选择空间模型坐标，历史响应表中的另一套坐标仅作差异留痕。

同页明确说明每个加载点25 kg、每点约245 N、两点合计约490 N，并与50 kg单点中心总荷载一致。因此双点质量标签按每点质量解释，`T0-08` 已给出每点力和总力，转换采用论文的 `g≈9.8 m/s²`。25 kg为论文直接证据，其他双点质量标签按用户确认的同源命名规则扩展。

40 kg单点偏心坐标已由用户明确确认为 `(60,15)` cm，与空间模型一致；历史 `(60,20)` cm 仅作差异留痕。至此22个工况的 accepted 坐标均已确定。

### 6.4 峰值完整性

D2_CH1 在加载和无荷载记录中观测到 8–11 个峰，物理点数为 8。22 个加载记录中有 37180 次计数跳变，2 个无荷载记录中有 148 次，总计 37328 次。加载记录仅 1332/399949 行恰好有 8 峰，无荷载记录没有 8 峰行。

用户图3明确说明“9个测点，但只取前8个，第九个跳过”，因此下游绑定规则已确定。对超出文档所述9峰的10/11峰状态，`T0-24` 仍只将前8个绑定物理点，并把第9及后续峰单独保留为 `WARN_COUNTS_ABOVE_DOCUMENTED_NINE`。`T0-14b` 继续保存原始完整波长集合；没有修改原始观测或删除异常记录。

### 6.5 历史方法和实验记录的处理

- **H01 / Channel mapping**：历史代码将 D1 全标为沥青、D2 CH1-CH3 标为土层（映射 B）；最新 Excel 为映射 A。 处理：用户图3已确认映射A；历史B只用于差异审计。
- **H02 / Load coordinates**：双点和偏心坐标硬编码，与最新 spatial_model 不一致。 处理：论文确认双点坐标，用户确认单点偏心 (60,15) cm；历史坐标仅留痕。
- **H03 / Pseudo zero baseline**：以 5 kg 单点中心工况作为二次基线。 处理：S2 只用同次加载前窗口；增量另标。
- **H04 / Cross-date baseline**：加载记录直接减历史无荷载统一基线。 处理：S1 评价历史基线，S2 使用同次基线。
- **H05 / Peak binding**：每行排序后取前 N 个峰；可变峰时可能发生点位错位。 处理：用户图3确认D2_CH1取前8个；10/11峰额外值保留并警告。
- **H06 / Response windows**：末 30% 作为稳态，全记录正最大值作为峰值，没有加载事件识别和带符号峰值。 处理：S2 重新识别事件和窗口。
- **H07 / Deflection units**：应变直接作为曲率积分，缺少中性轴距离；输出使用 a.u.。 处理：S4 显式 z、单位和边界零空间，只称相对挠度代理。
- **H08 / Gaussian sign and label**：高斯幅值下界为 0，且部分下游把波长拟合场称作位移。 处理：S5 允许带符号幅值并命名波长/微应变响应场。
- **H09 / PDE assumptions**：z_depth=0.02 m 为假设，传感器覆盖端点被用于 w=0 边界，网格与测点重合。 处理：S6 独立网格收敛、真实边界与中性轴敏感性。
- **H10 / Synthetic baseline figure**：基线图由随机数和指定漂移合成。 处理：新版图件只读取实验结果表。
- **H11 / Hard-coded PDE figure**：应变、预测和残差数组硬编码。 处理：S6 从求解器和观测表直接绘图。
- **H12 / Fallback localization**：缺失峰值位置用固定数组 [62,52,62,62,62] 代替。 处理：缺失保留并标记，不填人造结果。
- **H13 / Manual confidence**：置信度等级和矩阵为手工赋值，不是统计不确定性。 处理：S6 由敏感性、可辨识性和重采样计算不确定性。
- **H14 / Corrected branch scope**：修正分支虽改为同次基线，但仍沿用映射 B 和硬编码荷载坐标。 处理：逐项审计，不整包继承。
- **H15 / Derived-table provenance**：当前整理表没有随附完整生成脚本，且荷载坐标与空间模型冲突。 处理：新版从原始 TXT 和确认配置重建。
- **H16 / Missing-value handling**：历史修正脚本对缺失跟踪值进行最多 30 行双向插值。 处理：S1/S2 分开保存原始缺失掩码和处理值。
- **H17 / Dual-mass assumption**：历史 Mindlin 可行性代码将文件名质量除以加载点数，等价于假设标签为总质量。 处理：论文第7页确认双点标签为每点质量，历史总质量假设不采用。
- **H18 / Historical feasibility dependencies**：相关脚本导入仓库中不存在的 ZeroObservationSparse_v34/run_zero_observation，且涉及本次排除的学习方法。 处理：只登记，不执行、不纳入 S0-S7。

## 7. 异常问题与局限性

### Q01：荷载点坐标

- 问题：双点对称采用空间模型的 (60,15)/(60,35) cm，还是响应表及历史 MATLAB 的 (40,25)/(80,25) cm？双点不对称采用 (40,15)/(80,35)，还是 (40,25)/(90,25)？单点偏心 y=15 还是 20 cm？
- 证据与不可判定原因：9 个工况、17 个逐点定义冲突；原始 TXT 只有波长和时间，没有荷载坐标。
- 原所需输入：请提供加载布置照片/试验日志，或明确指定每组工况唯一坐标来源。
- 当前解决状态：**RESOLVED__ALL_LOAD_COORDINATES**。
- 裁决证据：Paper page 7 resolves dual-point arrangements; user confirms single eccentric (60,15) cm
- 剩余问题：无。单点偏心由用户明确确认为 (60,15) cm；历史 (60,20) cm 仅留作差异记录。
- 影响：`S0；S2/S3/S5/S6`；S0 阻断：**否**。

### Q02：双点质量标签

- 问题：5/10/25/35/40 kg 双点文件的质量是两加载点总质量，还是每点各自质量？
- 证据与不可判定原因：TXT 不记录砝码质量或力，仓库无称量/加载日志；响应幅值不能唯一反演该语义。
- 原所需输入：请确认 total 或 per-point，并说明两点是否等重。
- 当前解决状态：**RESOLVED__PER_POINT_MASS_LABEL**。
- 裁决证据：Paper page 7: 25 kg per point, approximately 245 N per point and 490 N total
- 剩余问题：无。25 kg由论文直接确认，其他双点标签按用户确认的同源命名规则解释。
- 影响：`S0；S3/S5/S6 的力与幅值`；S0 阻断：**否**。

### Q03：通道映射版本

- 问题：是否确认以 2026-11-02 数据 main 的原始 Excel 映射 A 为唯一定义，并弃用历史基线表和 CorrectedData_v2 的映射 B？
- 证据与不可判定原因：A/B 在 6 个通道、42 个通道点序号上冲突；现有波长表的串名来自其中一套映射，不能作为独立裁决证据。
- 原所需输入：请确认 A，或提供两台解调仪接线记录/安装清单以重新判定。
- 当前解决状态：**RESOLVED__MAPPING_A_BY_USER_FIG3**。
- 裁决证据：_source/references/user_supplied/fig3_channel_mapping.png
- 剩余问题：无。历史映射B仅保留作差异审计，下游采用A。
- 影响：`S0；所有层位和空间结论`；S0 阻断：**否**。

### Q04：峰序与物理点序

- 问题：TXT 中峰的出现顺序是否等于各串 PointIndex 安装顺序？D2_CH1 出现 8–11 个峰时，哪些峰对应 8 个物理 FBG？
- 证据与不可判定原因：Excel 只有通道到串的映射，没有串内安装顺序或标称波长清单；可变峰使简单取前 8 个不可靠。
- 原所需输入：请提供串内安装顺序、各 FBG 标称波长或标定记录；确认前不能冻结点级映射。
- 当前解决状态：**RESOLVED_RULE__COUNTS_ABOVE_NINE_WARN**。
- 裁决证据：User fig1/fig2/fig3: dynamic channel spans, PointIndex coordinates, D2_CH1 first eight and skip ninth
- 剩余问题：10/11峰记录保留WARN；下游只取前8个，额外峰全部保存在T0-24，不修改原始记录。
- 影响：`S0；S1/S2 峰值跟踪`；S0 阻断：**否**。

### Q05：FBG 标定系数

- 问题：历史 1.2 pm/με 是否适用于本批传感器？是否有温度交叉敏感系数？
- 证据与不可判定原因：该常量只见于历史代码，仓库无标定证书。
- 原所需输入：提供厂家标定或实验标定；未确认时 S2 应变只能标为条件换算。
- 当前解决状态：**PARTIAL__PAPER_CALIBRATION_ADOPTED__TEMPERATURE_INPUT_MISSING**。
- 裁决证据：Paper page 9: k_epsilon=0.79 and k_T=7.55e-6/degC
- 剩余问题：S2仍需逐工况环境温度T0/TP；不能只用历史1.2 pm/με。
- 影响：`S2/S4/S6`；S0 阻断：**否**。

### Q06：温度参考与补偿

- 问题：D2_CH4 的温度标定曲线和结构 FBG 温度补偿系数是什么？
- 证据与不可判定原因：只有一个温度参考波长通道，无温度—波长标定关系。
- 原所需输入：提供温度标定；否则保留未补偿标记并评估漂移敏感性。
- 当前解决状态：**PARTIAL__COEFFICIENT_KNOWN__PER_CASE_TEMPERATURE_MISSING**。
- 裁决证据：Paper pages 9-10 and Figure 4
- 剩余问题：需要逐工况环境温度记录或可复现数字化表；T-sensor只作参考核查。
- 影响：`S1/S2/S3`；S0 阻断：**否**。

### Q07：中性轴与真实边界

- 问题：各纵向串相对中性轴距离、独立位移锚点、试件真实支撑/边界分别是什么？
- 证据与不可判定原因：空间模型仅给埋深，历史 z_depth=0.02 m 和端点边界均无独立证明。
- 原所需输入：提供结构层参数、位移计或边界说明；否则 S4 只给相对代理，S6 做条件敏感性分析。
- 当前解决状态：**PARTIAL__REPRESENTATIVE_NEUTRAL_AXIS__SENSITIVITY_REQUIRED**。
- 裁决证据：Paper pages 11-12: zn=0.2483 m, da=0.0117 m, ds=-0.1183 m; representative moduli
- 剩余问题：中性轴参数不是材料实测反演值，S4/S6仍需敏感性；独立位移锚点仍缺失。
- 影响：`S4/S6`；S0 阻断：**否**。

### Q08：整理表生成记录

- 问题：当前 reorganized_dataset 的完整生成脚本和参数记录是否在仓库外？
- 证据与不可判定原因：main 只有结果和简要 manifest，缺少可复现生成程序。
- 原所需输入：如有请补充；新版可不依赖它，但历史结果复核需要。
- 当前解决状态：**OPEN**。
- 裁决证据：nan
- 剩余问题：当前 reorganized_dataset 的完整生成脚本和参数记录是否在仓库外？
- 影响：`S7 历史对照`；S0 阻断：**否**。


此外，本阶段存在以下证据边界：

1. 空间模型尺寸和埋深是仓库声明，未找到独立施工图或安装测量记录。
2. 当前整理表缺少完整生成脚本，历史结果可对照但不能直接复现其全部处理细节。
3. S0 只核查历史加载事件表的时间元数据，未把历史 `load_onset_s` 当作已验证真值；事件识别属于 S2。
4. 没有用荷载响应最大点位置反推真实荷载坐标，也没有用响应层间强弱反推传感器层位。

## 8. 验收检查清单

| 检查项 | 结果 |
|---|---|
| 两个仓库完整历史、分支和代码已阅读并固定提交 | PASS |
| 50 个 TXT 全量扫描，44 个加载文件按工况成对 | PASS |
| 当前文件、历史原始文件和跨仓库无荷载文件哈希留痕 | PASS |
| 原始 Excel、空间几何和 22 工况信息表已生成 | PASS |
| 高分辨率 PNG、PDF、绘图数据与脚本齐全 | PASS（最终技术验证见 T0-18） |
| 唯一通道—传感器串映射已确认 | **PASS：用户图3确认A，历史B留痕** |
| TXT 峰序—物理 PointIndex 及 D2_CH1 绑定规则已确认 | **PASS：图1/2/3确认；10/11峰保留WARN** |
| 双点荷载坐标冲突已解决 | **PASS：论文第7页确认空间模型坐标** |
| 双点质量标签总/单点语义已确认 | **PASS：每点质量，25 kg/点由论文直接确认** |
| 单点偏心坐标已确认 | **PASS：用户明确确认 (60,15) cm** |
| S0 总体科学验收 | **PASS** |

技术验证和科学验收分开记录：`T0-18_stage_validation.csv` 中的 `PASS` 只表示交付物或计算检查通过，不能覆盖上述物理阻断项。

## 9. 下一阶段所需输入

S0 的全部科学阻断已解除，以下上游输入已经冻结并可供 S1 使用：

1. `T0-06_sensor_mapping_unified.csv`：映射A、PointIndex、层位、方向、坐标和绑定规则；
2. `T0-08_load_case_unified.csv`：22个工况的唯一 accepted 坐标、每点质量语义和力值；
3. `T0-24_d2_ch1_extra_peak_preservation.csv`：前8峰绑定及额外峰保留规则；
4. 论文、用户原图、OCR结果、用户坐标确认和全部输出哈希。

**本次在 S0 停止，不执行 S1 基线计算；进入 S1 仍需用户明确批准。**
