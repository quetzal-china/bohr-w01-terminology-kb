# Terminology Run Summary — C02-SUPPLEMENT-A (build)

## Overview
- **Case**: C02-SUPPLEMENT-A — 多孔材料物理吸附术语补充建表任务
- **Mode**: `build`
- **Domain / Subfield**: 材料科学 / 多孔材料气体吸附与孔结构表征
- **Scope**: 孔分类与孔径分布, 孔容与比表面积, 吸附表征曲线及回滞
- **Target Term Count**: 6 (scope control, never padded)
- **Network Policy**: `offline_materials_only` (network_used=`False`)

## Counts
- Collected terms (`terms.json`): **6**
- Pending terms (`pending.json`): **1**
- Sources (`sources.json`): **8** entries (**8** unique `work_id`)
- Evidence records (`evidence.json`): **17**
- Change records (`changes.json`): **0**

## Collected Terms
| term_id | zh | en | subfield | evidence_ids |
|---|---|---|---|---|
| `T001` | 微孔 | micropore | 孔分类与孔径分布 | EV001, EV002 |
| `T002` | 介孔 | mesopore | 孔分类与孔径分布 | EV003, EV004, EV005 |
| `T003` | 微孔容 | micropore volume | 孔容与比表面积 | EV006 |
| `T004` | BET 比表面积 | Brunauer–Emmett–Teller surface area | 孔容与比表面积 | EV007, EV008 |
| `T005` | 吸附等温线 | adsorption isotherm | 吸附表征曲线及回滞 | EV009, EV010, EV011 |
| `T006` | 吸附回滞 | adsorption hysteresis | 吸附表征曲线及回滞 | EV012, EV013, EV014 |

## Pending Terms
- `T007` **孔径分布** / *pore size distribution*: 缺少定义证据。NIST 摘录只有函数名称，中文摘录说明估算来源及用途。仍需能够确定分布量、尺寸变量及表达形式的定义或公式原文。

## Key Changes & Provenance
- None (`changes.json` retained as valid empty array).

## Limitations & Unfinished Items
- 本次仅阅读本地索引所附的 13 段摘录，8 项来源的阅读范围均为 excerpt_only。未核读全文。
- 本地材料没有逐字中英并列的术语证据。对译基于条目名、定义和上下文，微孔容的中文词形为编译对译。
- 孔径分布缺少定义或公式原文，保留待补证。

## Additional Notes
- 8 项来源分别对应 8 个唯一 work_id。自动预检产出 0 个候选，随后逐条研读摘录并编制草案。
- 按 6 条目标范围收录。大孔、总孔容和外比表面积作为邻近概念用于说明边界。
- 术语表从零建立，无旧表或人工修订。证据引文和定位从本地索引按 ID 读取。
