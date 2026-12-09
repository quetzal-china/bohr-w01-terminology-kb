# W01｜科研写作｜专业领域中英术语库建设 — 提交说明

## 好任务

本 Skill（`bilingual-terminology-kb`）面向科研写作中的**专业领域中英术语库建设、既有术语表核验与版本持续维护**三类核心任务（对应 `build`、`audit`、`maintain` 三种运行模式），以公开参考套件“材料科学｜多孔材料的气体吸附与孔结构表征”为直接验证场景，并可无缝复用到其他声明领域与子方向。

- **适用对象与场景**：需要从真实中英文文献摘录中积累可回查术语表、对既有词库进行逐条学术溯源核验（排假引文、纠中英错配、归并重复词形）、或按公开变更请求迭代维护术语库的科研人员、期刊编辑与写作 Agent。
- **典型输入**：符合 `writing25-input@1.0` 的 `input.json`（声明 `mode`、`domain`/`subfield`/`scope`、`target_term_count`、`network_policy` 及相对路径）、`sources.json`（含稳定 `source_id`/`work_id` 与有限原文 `excerpts`），以及维护/评审模式下的 `existing-library.json`、`existing-evidence.json` 和 `change-requests.json`。
- **期望产出**：独立输出目录下的 7 个标准 UTF-8 交付文件（`terms.json`、`pending.json`、`sources.json`、`evidence.json`、`changes.json`、`run-log.json`、`summary.md`）、`raw/` 自动原始输出快照目录，以及严格满足 `/input/case.json` `output_contract` 的 `/app/output/result.json`。
- **明确不处理的情况**：
  1. 在 `offline_materials_only` 策略下不联网检索，不伪造未提供的全文阅读记录；
  2. 不为凑满 `target_term_count` 编造术语、转述冒充原文引文或把“仅出现关键词”当作“定义已核实”；
  3. 不输出二进制格式（如 `.xlsx`/`.docx`/`.pdf`），不将 `collected` 收录状态等同于第三方学术评审通过。
- **任务价值**：科研写作中的术语误译（如将“总孔容”误配为 `specific surface area`）与概念混用（如将“孔径分布”与单一“孔宽”混为一谈）往往源于缺乏可回查原文证据与版本溯源机制。将术语整理流程固化为“基线诊断 → 规则约束推理 → 标准化落盘 → 零编造确定性门控 → 契约输出”的闭环，可显著降低人工逐条核对成本并杜绝幻觉引文。

---

## 好作品

本 Skill 全部采用 **Python 标准库**（零外部依赖，严禁 `cv2`），通过清晰的职责分层将推理与确定性校验解耦：

1. **入口规范 `SKILL.md`**（113 行，合法 YAML frontmatter）：
   - 强制 **Step 0** 读取 `/input/case.json`、`/input/task.md`、案例 `input.json` 与 `environment/resources.yaml`；
   - 明确离线诚实原则（`missing` / `unread` / `access_failed` / `concept_mismatch`）、不重复计数 `source-cards/` 与同论文 `work_id`、以及完整的 5 步闭环调用协议。
2. **规则与 Schema 参考 `references/AUDIT_AND_SCHEMA_RULES.md`**：
   - 提供 7 类交付文件与中间草案 `draft.json` 的标准 JSON 结构；
   - 给出 `build`/`audit`/`maintain` 三模式判定准则、科学概念防误并清单（孔宽 vs 孔径分布、比表面积 vs 总孔容、吸附等温线 vs 回滞环、微孔/介孔/大孔边界）及原文短引文 vs 编者转述正反示例。
3. **4 个纯标准库确定性脚本（`scripts/`）**：
   - `inspect_terminology.py`（Step 1）：解析 `input.json` 及关联材料，统计 `source_id` 与去重 `work_id`（自动识别同论文多入口）、扫描旧表缺失字段/断链 `evidence_id`/缺失 `locator`/非法 `support_type`/引文转述或偏离/潜在单复数重复词形，并枚举 `change_requests`。
   - `build_outputs.py`（Step 3）：将候选草案落盘为标准 UTF-8 的 7 个文件，并在 `<output_dir>/raw/` 自动保存原始输出快照；当 `pending` 或 `changes` 为空时仍保留合法空数组 JSON，且强制禁止覆盖输入 `materials/` 目录。
   - `verify_terminology.py`（Step 4）：强确定性自检门控（PASS 返回 `0`，FAIL 返回 `1`），依次校验：7 文件完整性与严格 UTF-8/无 `NaN` JSON；`terms.json`/`pending.json` 全部 10 个必需字段与合法 `status`；**原文短引文零编造校验**（NFKC + 空白规范化子串比对，拦截任何编者转述或虚构引文）；引用完整性（`evidence_ids` → `evidence.json`、`source_id`/`excerpt_id` → `sources.json`、`support_type ∈ {term_usage, definition, bilingual_mapping}`）；`audit`/`maintain` 模式下的旧 `term_id` 保留与合并去向（`merged_into`）及 `changes.json` 的 `before`/`after` 完整性；`raw/` 快照与 `run-log.json` 网络策略一致性。
   - `write_result.py`（Step 5）：核实全部交付文件与 `raw/` 均存在且非空后，以 `allow_nan=False` 生成符合 `/input/case.json` `output_contract` 的 `/app/output/result.json`。
4. **复用到新案例**：只需提供符合 `writing25-input@1.0` 的新领域 `input.json` 与 `sources.json`（及可选旧表/变更请求），按 `SKILL.md` Step 0 → Step 5 执行即可，无需修改任何脚本代码。

---

## 好效果

我们在本地 Python 3.13 虚拟环境（`PYTHONDONTWRITEBYTECODE=1`）下对本 Skill 完成了真实自动化验证与打包合规检查（不编造任何未执行的基准分或外部对照增益）：

1. **三模式端到端闭环验证（`tests/test_w01.py`，`pytest -v` 9/9 全部通过，耗时 1.19s）**：
   - **C01（`audit`）**：构建含 7 条旧表条目（含 `micropore`/`micropores` 单复数重复、`总孔容` 错配 `specific surface area`、编者转述冒充原文、缺失 `locator` 与无文献来源旧笔记）的离线情景；`inspect_terminology.py` 准确检出全部 4 类异常；经归并、修订与转入 `pending.json` 后，通过 `build_outputs.py`、`verify_terminology.py`（PASS）与 `write_result.py` 全链路检查。
   - **C02（`build`）**：从离线文献摘录建表，5 条证据充分术语收录进 `terms.json`，1 条仅见关键词/全文受限术语路由进 `pending.json`（不凑数），`changes.json` 保留合法空数组，全链路校验 PASS。
   - **C03（`maintain`）**：沿用旧表并加载 6 项变更请求（含同论文多入口 `work_id=W01` 识别、重复词形合并记录 `merged_into`、中英错配修复、全文 `access_failed` 诚实转入待补证），旧 `term_id` 零丢失，全链路校验 PASS。
2. **负面拦截与稳定性回归验证**：
   - 编造/转述 `quote` 注入 → `verify_terminology.py` 准确拦截并返回 `FAIL`；
   - 断链 `evidence_id` 注入 → 准确拦截并返回 `FAIL`；
   - 非法 `support_type` 注入 → 准确拦截并返回 `FAIL`；
   - `audit` 模式静默删除旧 `term_id` → 准确拦截并返回 `FAIL`；
   - `sys.modules["cv2"] = None` 回归测试 → 全部 4 个脚本零报错运行；
   - 缺失交付文件时 `write_result.py` 拒绝生成 `result.json` 并返回非零退出码。
3. **官方输入冒烟测试与打包合规检查（`tools/pack_check.py`）**：
   - `inspect_terminology.py` 对官方 `cases/C01/input.json`、`C02/input.json`、`C03/input.json` 均解析通过（退出码 0）；
   - `pack_check.py` 验证 `skill/` 仅含纯文本文件、无 `__pycache__`/`.pyc`/二进制、无密钥泄露、全部脚本仅使用 Python 标准库、`SKILL.md` 满足前端元数据与行数上限。
4. **已知限制**：
   - 当前未提交基础 Agent 对照组实验，因此不主张具体量化质量/效率增益分值；
   - `verify_terminology.py` 负责结构、引用与原文短引文零编造的确定性核验，不能替代领域专家对语义定义细微学术争议的最终同行评审；
   - 离线环境下遇到 `access_failed` 或仅含摘要/关键词的文献时，相关条目只能保留在 `pending.json` 等待补充全文证据。
