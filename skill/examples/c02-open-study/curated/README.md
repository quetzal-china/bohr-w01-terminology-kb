# 术语库 1.0.1 复核版

本版由整理 Agent 对已封存的 [Skill 组原始结果](../enabled/terms.json) 做运行后编辑。双方原始记录和配对评分沿用各自归档。所有术语 ID、证据 ID 和来源 ID 均可跨版本回查。

| 文件 | 内容 |
|---|---|
| [terms.json](terms.json) | 4 条收录。微孔、介孔、BET 比表面积、吸附等温线 |
| [pending.json](pending.json) | 3 条待补证。微孔容和吸附回滞需中文学术用例，孔径分布需定义或公式 |
| [changes.json](changes.json) | 4 条编辑记录，含变更字段的前后值、依据和关联证据 ID |
| [evidence.json](../enabled/evidence.json) | 原始逐条引文，按 `evidence_id` 查找，再用 `source_id`、`excerpt_id` 回查材料 |
| [sources.json](../fixture/materials/sources.json) | 冻结来源、DOI 或链接、摘录位置、实际阅读范围和版权信息 |
| [input.json](../fixture/input.json) | 自备的公开补充建表任务 |

BET 比表面积与吸附等温线保留短引可以支持的定义和边界。微孔容与吸附回滞保留工作译名供后续核查。孔径分布已有中英文用例，其分布量、尺寸变量和表达形式尚待核实。复核范围限于冻结摘录，三项补证尚未完成。
