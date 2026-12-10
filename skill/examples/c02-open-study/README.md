# 多孔材料术语补充对照

本案例为自行准备的离线补充任务 `C02-SUPPLEMENT-A`。官方 C02 数据集另外核对，公开下载包缺文献材料。两臂同时以不同全新 Codex 会话运行，工作目录仅含相同输入和公共指令，Skill 组另有候选提交 `e3a6c07` 的原始 `skill/`。候选 Skill 归档 SHA-256 为 `24efa80d8d68b2a899e701c2bee72a0875428e6e42f4dbb8fa771dd0ff210981`。两臂同用 Codex CLI 0.174.0、gpt-6.2-sol（low）、workspace-write、关闭 web search、禁止审批，40 次工具调用或 20 分钟停止。提示词见 `PROMPT.txt`，两臂均无参考答案，禁止调用外部 Agent 和联网查资料。外部记录表明只使用了本地文件和 PowerShell/Python 命令。Codex 推理本身使用在线模型服务。DeepSeek Harness 本机无可用认证，本轮未复现官方模型或评测环境。

| 实测项 | 基础 Agent | Skill |
|---|---:|---:|
| 收录／待补证 | 6 / 1 | 6 / 1 |
| 冻结索引原文引文匹配 | 17/17 | 17/17 |
| 证据链接断开、重复 ID 或引文定位不一致 | 0 | 0 |
| 外部墙钟耗时 | 107.134 s | 118.577 s |
| CLI 工具事件（按调用 ID 去重） | 5 | 7 |
| CLI 输入／输出 token | 145315 / 4374 | 174186 / 4816 |

两种模式均一次完成，无人工修订；固定案例下未观测到质量或效率净增益。基础组在没有预置 Skill 的情况下按公共交付说明自行写过一个后置 Skill 草案。Skill 组实际执行了预审、产物生成、校验与结果合约脚本。外部测量从启动进程到退出，包含代理环境启动与模型服务延迟；仅运行一对，无误差区间。计时用单调时钟。token 来自 CLI 的 `turn.completed.usage`，缓存输入与推理输出各自是子项，不另计入合计。

`RUBRIC.md` 为两臂运行前冻结的复核方法。执行 `PYTHONDONTWRITEBYTECODE=1 python score.py fixture/materials/sources.json baseline enabled` 可重算 `metrics.json`。术语语义逐条复核见 `term-review.md`。`raw-events.txt` 是原始 CLI JSONL，公开副本仅替换本机工作路径与会话 ID。部分运行记录同样去掉绝对路径，内容无手工优化。原文件和公开副本的字节级 SHA-256 见 `hashes.json`。保持原始换行字节即可重算散列。

材料准备时检索了 IUPAC Gold Book、NIST/BAM 实践指南和两份中文期刊资料。两臂只读冻结的 13 个短引文片段，未在线检索或访问全文。来源 DOI、定位、阅读范围与版权声明见 `fixture/materials/sources.json`。IUPAC 条目按 CC BY-SA 4.0 署名引用，公共指南和中文期刊只保留核查需要的短句，版权归各权利人。案例及运行记录未接受来源机构赞助，文献出处不表示背书。
