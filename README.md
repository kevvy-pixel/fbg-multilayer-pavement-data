# FBG 多层沥青路面试验数据：重建发布版 `rebuilt-data-v1`

本仓库保存多层沥青路面 FBG 试验的**原始记录、已验收的传感器与荷载定义、质量警告及 S0 审计证据**。原始 TXT 未改写，历史错误映射和旧整理表未混入本发布版。

> 范围说明：当前完成的是 S0 原始数据审计与空间映射核查。S1–S7 尚未执行，因此本发布版**不包含重新计算的无荷载质量权重、同次加载前基线响应矩阵、微应变数据库、相对挠度或 PDE 反演结果**。旧版 `Reorganized_Response_Matrix`、`CorrectedData_v2` 等派生表不作为本版数据产品发布。

## 1. 数据规模与验收状态

- 22个加载工况，每个工况包含 Demod1、Demod2 两份记录，共44个加载TXT。
- 6个独立无荷载TXT，其中 Demod1 四个、Demod2 两个。
- 原始文件共50个，完整解析得到 **1,045,718** 个有效数据行。
- 50个结构 FBG 测点，另有1个温度参考点。
- S0 科学验收：**PASS**；技术验证无失败。
- 仍保留的质量警告：采样间隙、D2_CH1 可变峰计数，以及后续温度补偿所需的逐工况环境温度缺失。

机器可读摘要见 [`release_manifest.json`](release_manifest.json)，S0 报告见 [`audit/S0_REPORT.md`](audit/S0_REPORT.md)。

## 2. 目录结构

```text
├── raw_data/                       # 50个原始TXT，内容未修改
│   ├── Demod1/                     # 22个加载记录
│   ├── Demod2/                     # 22个加载记录
│   ├── demo1无工况结果/             # 4个Demod1无荷载记录
│   └── demo2无工况结果/             # 2个Demod2无荷载记录
├── mapping/                        # 已验收通道映射、逐点坐标和原始Excel证据
├── load_cases/                     # 22个工况的唯一 accepted 荷载定义
├── quality/                        # 原始完整性、通道配置、可变峰和警告表
├── audit/                          # S0报告、历史差异、验证结果和图件
├── references/                     # 论文及用户提供的三张试验说明原图
├── code/                           # 无第三方依赖的TXT解析和发布校验脚本
├── file_inventory.csv              # 发布文件SHA-256清单
├── release_manifest.json           # 版本、规模、来源及范围
└── DATA_DICTIONARY.md              # 文件与字段说明
```

## 3. 原始TXT读取规则

每条数据行依次为：

```text
timestamp  count_CH1  count_CH2  count_CH3  count_CH4  wavelength_values...
```

必须先用**当行**的四个峰数切分后续波长值，不能使用固定列号。以 `8,6,8,6` 为例：

| 通道 | 波长值在当行峰值序列中的位置 | 通道内点序号 |
|---|---:|---|
| CH1 | 1–8 | 1–8 |
| CH2 | 9–14 | 1–6 |
| CH3 | 15–22 | 1–8 |
| CH4 | 23–28 | 1–6 |

若某一行峰数发生变化，后续通道的起点必须随当行计数移动。例如 D2_CH1 出现9、10或11个峰时，不能仍按8个峰计算 CH2 的起点。

提供的 `code/enlight_txt.py` 已按上述规则解析；原始值、峰数和顺序均保留。

## 4. 解调仪和通道映射

两台设备在文件头中使用相同 IP `10.0.0.55`，但序列号不同：**Demod1=HIAH5Z，Demod2=HIAH62**。关联文件时必须使用目录和序列号，不能只靠IP。

加载记录实测采样率均约为30.303 Hz。两台设备的硬件采样参数和保存间隔不同，详见 `quality/demodulator_config_summary.csv`。

最终采用**映射A**，依据为原始 Excel 和用户提供的通道对应图3：

| 解调仪 | CH1 | CH2 | CH3 | CH4 |
|---|---|---|---|---|
| Demod1 | SAL1，沥青纵向，8点 | SAT1，沥青横向，6点 | SSL1，土层纵向，8点 | SST，土层横向，6点 |
| Demod2 | SAL2，沥青纵向，物理8点 | SAT2，沥青横向，6点 | SSL2，土层纵向，8点 | 温度参考，1点 |

历史映射B仅保留在 `audit/historical_mapping_conflicts.csv` 供差异审计，不用于本版数据。

### D2_CH1 特殊规则

用户图3明确注明：D2_CH1 原始说明为9个峰，但物理测点为8个，**只取前8个，第九个跳过**。

实际记录中还出现10、11个峰。本版统一规则为：

- 下游物理映射只绑定文件顺序中的前8个峰；
- 第9及后续峰不修改、不丢失，全部保存在 `quality/d2_ch1_extra_peak_preservation.csv`；
- 10/11峰状态标记为 `WARN_COUNTS_ABOVE_DOCUMENTED_NINE`，不得静默忽略；
- `quality/peak_count_change_events.csv` 保留全部37,328次计数跳变，供 S1/S2 质量评价。

## 5. 测点坐标与结构几何

坐标原点位于模型顶面左下角；`x` 沿长度方向，`y` 沿宽度方向，`z` 向下为负。空间模型声明尺寸为120 cm × 50 cm × 30 cm，层界面为 `z=-8/-12 cm`，沥青层与土层传感器分别为 `z=-4/-17 cm`。

| 传感器串 | 层位 | 方向 | 点数 | 起点/cm | 终点/cm |
|---|---|---|---:|---|---|
| SAL1 | 沥青 | 纵向 | 8 | (50,25) | (85,25) |
| SAL2 | 沥青 | 纵向 | 8 | (37,18) | (72,18) |
| SAT1 | 沥青 | 横向 | 6 | (101,8) | (101,33) |
| SAT2 | 沥青 | 横向 | 6 | (42.5,12.5) | (42.5,37.5) |
| SSL1 | 土层 | 纵向 | 8 | (31.5,25) | (66.5,25) |
| SSL2 | 土层 | 纵向 | 8 | (44.5,19.5) | (79.5,19.5) |
| SST | 土层 | 横向 | 6 | (90,8) | (90,33) |

相邻点标称间距均为5 cm。全部50个结构点已与用户图2逐点核对，详见：

- `mapping/sensor_point_coordinates_accepted.csv`：50个结构点；
- `mapping/sensor_mapping_accepted.csv`：50个结构点加1个温度参考点；
- `mapping/sensor_string_geometry.csv`：串级几何与间距核查。

## 6. 荷载工况统一定义

完整逐工况数据见 [`load_cases/load_cases_accepted.csv`](load_cases/load_cases_accepted.csv)。

| 类型 | 工况数 | 质量标签/kg | accepted 坐标/cm | 质量语义 |
|---|---:|---|---|---|
| SingleCenter | 9 | 5,10,20,30,40,50,60,70,80 | (60,25) | 单点质量 |
| SingleEccentric | 1 | 40 | **(60,15)，由用户明确确认** | 单点质量 |
| LongitudinalLine | 4 | 40 | x=30,42.5,90,95；y=25 | 单点质量 |
| DualSymmetric | 5 | 5,10,25,35,40 | (60,15)、(60,35) | **每点质量** |
| DualAsymmetric | 3 | 5,10,25 | (40,15)、(80,35) | **每点质量** |

双点坐标以论文第7页 §2.3/Table 3 为基准，与空间模型一致。论文明确说明25 kg双点工况为**每点25 kg**，每点约245 N、两点合计约490 N，与50 kg单点中心工况总荷载一致。

按用户确认的同源命名规则，其他双点文件也按每点质量解释：

```text
F_each = 9.8 × mass_label_kg
F_total = n_load_points × F_each
```

其中 `g=9.8 m/s²` 与论文一致。25 kg由论文直接证明；5、10、35、40 kg双点标签属于同一命名规则的应用，并非论文逐项列出。

## 7. 无荷载记录与质量警告

独立无荷载记录仅用于后续 S1 的稳定性和质量评价，**不得替代同次试验加载前基线**。5 kg加载工况不是零荷载记录。

当前保留以下警告，不删除相关数据：

1. **采样间隙**：`Demod1/50kg单点中心加载.txt` 和 `Demod2/50kg单点中心加载.txt` 各有一次超过两倍中位采样间隔的间隙，最大间隔分别为2.165 s和2.116 s。
2. **D2_CH1 可变峰**：加载和无荷载记录中出现8–11个峰；按已确认规则绑定并保留全部额外峰。
3. **文件头时间**：文件头日期与首条数据时间可能不同，后续分析必须使用实际数据行时间戳。
4. **温度补偿输入**：论文给出 `kε=0.79`、`kT=7.55×10⁻⁶/°C`，但当前仓库未包含逐工况环境温度 `T0/TP`。在这些数据补齐前，不能声称已完整复现论文的温度补偿应变。
5. **相对位移限制**：论文及当前证据均未提供独立位移锚点；后续只能谨慎表述相对挠度或位移代理，不能直接认定真实绝对位移。

逐文件和逐通道统计见 `quality/`，汇总警告见 `quality/collection_warnings.csv`。

## 8. 与历史版本的关系

本版有意不发布以下旧内容：

- 映射B及由它生成的层位/坐标标签；
- 与已确认坐标冲突的旧荷载字段；
- 以5 kg加载工况作为伪零基线的响应；
- 未区分原始缺失与插值填补的旧动态训练表；
- 历史合成曲线、硬编码残差、固定回退值和手工置信度。

详细历史差异和处理原则见 `audit/historical_method_risks.csv`、`audit/historical_mapping_conflicts.csv` 和 `audit/historical_load_coordinate_conflicts.csv`。这些文件仅用于审计，不是新版响应数据。

## 9. 校验与复现

校验脚本只使用 Python 标准库，不需要 pandas、NumPy 或 MATLAB：

```bash
python3 code/validate_release.py
```

脚本将重新读取全部50个TXT，检查：

- 每行峰数与波长值数量、时间戳、有限数值及文件哈希；
- 原始数据行数是否合计为1,045,718；
- 51个映射条目、50个结构测点和22个荷载工况；
- 双点质量语义、力值及单点偏心 `(60,15) cm`；
- `file_inventory.csv` 中全部文件的SHA-256。

校验成功返回退出码0，并打印PASS摘要。原始解析器也可独立使用：

```python
from code.enlight_txt import iter_enlight_records

for timestamp, channels in iter_enlight_records("raw_data/Demod1/10kg单点中心加载.txt"):
    # channels[0]、channels[1]……分别对应当行CH1、CH2……的波长列表
    pass
```

## 10. 证据来源与后续范围

- 原始数据仓库审查版本：`0b3d1ee18791d7a23f7b49b8f8d5452cd21ee5c1`。
- 建模代码仅用于历史方法审查，不在本数据仓库重新发布。
- 论文：*Baseline Response Characterization and Relative Vertical Displacement Reconstruction of Multi-Layer Asphalt Pavements Based on Quasi-Distributed FBG Monitoring Information*，DOI [`10.3390/sym18081324`](https://doi.org/10.3390/sym18081324)。
- 用户提供的三张原始说明图及哈希位于 `references/user_supplied/`。
- S0报告、验收表和7组PNG/PDF图位于 `audit/`。

下一阶段是 S1 无荷载基线与传感器质量分析。只有在该阶段另行完成并验收后，才应发布传感器质量权重；S2 响应数据库及后续反演结果也应分别版本化，不得与本版原始定义混用。
