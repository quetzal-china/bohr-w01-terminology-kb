# W01｜科研写作｜专业领域中英术语库建设 — 提交说明

## 好任务

本 Skill（`bilingual-terminology-kb`）面向科研写作中的**专业领域中英术语库建设、既有术语表核验与版本持续维护**三类核心任务（对应 `build`、`audit`、`maintain` 三种运行模式），以公开参考套件“材料科学｜多孔材料的气体吸附与孔结构表征”为直接验证场景，并可复用到其他声明领域与子方向。

- **适用对象与场景**：需要从真实中英文文献摘录中积累可回查术语表、对既有词库进行逐条学术溯源核验（排假引文、纠中英错配、归并重复词形）、或按公开变更请求迭代维护术语库的科研人员、期刊编辑与写作 Agent。
- **典型输入**：符合 `writing25-input@1.0` 的 `input.json`（声明 `mode`、`domain`/`subfield`/`scope`、`target_term_count`、`network_policy` 及相对路径）、`sources.json`（含稳定 `source_id`/`work_id` 与有限原文 `excerpts`），以及维护/评审模式下的 `existing-library.json`、`existing-evidence.json` 和 `change-requests.json`。
- **期望产出**：独立输出目录下的 7 个标准 UTF-8 交付文件（`terms.json`、`pending.json`、`sources.json`、`evidence.json`、`changes.json`、`run-log.json`、`summary.md`）、`raw/` 自动原始输出快照目录，以及严格满足 `/input/case.json` `output_contract` 的 `/app/output/result.json`。
- **明确不处理的情况**：
  1. 在 `offline_materials_only` 策略下不联网检索，不伪造未提供的全文阅读记录；
  2. 不为凑满 `target_term_count` 编造术语、转述冒充原文引文或把“仅出现关键词”当作“定义已核实”；
  3. 不输出二进制格式（如 `.xlsx`/`.docx`/`.pdf`），不将 `collected` 收录状态等同于第三方学术评审通过。
- **任务价值**：科研写作中的术语误译（如将“总孔容”误配为 `specific surface area`）与概念混用（如将“孔径分布”与单一“孔宽”混为一谈）往往源于缺乏可回查原文证据与版本溯源机制。将术语整理流程固化为“基线诊断 → 确定性预审与原文候选抽取 → 规则约束推理 → 标准化落盘 → 零编造确定性门控 → 契约输出”的闭环，将原文候选、可追溯定位和待补证原因保留给复核者。

---

## 好作品

本 Skill 全部采用 **Python 标准库**（零外部依赖，严禁 `cv2`），通过清晰的职责分层将推理与确定性校验解耦：

1. **入口规范 `SKILL.md`**（含 YAML frontmatter）：
   - 强制 **Step 0** 读取 `/input/case.json`、`/input/task.md`、案例 `input.json` 与 `environment/resources.yaml`；
   - 明确离线诚实原则（`missing` / `unread` / `access_failed` / `concept_mismatch`）、不重复计数 `source-cards/` 与同论文 `work_id`、以及接入 `precheck_candidates.py`（Step 1.5）后的完整闭环调用协议。
2. **规则与 Schema 参考 `references/AUDIT_AND_SCHEMA_RULES.md`**：
   - 提供 7 类交付文件与中间草案 `draft.json` 的标准 JSON 结构；
   - 给出 `build`/`audit`/`maintain` 三模式判定准则、科学概念防误并清单（孔宽 vs 孔径分布、比表面积 vs 总孔容、吸附等温线 vs 回滞环、微孔/介孔/大孔边界）及原文短引文 vs 编者转述正反示例。
3. **5 个纯标准库确定性脚本（`scripts/`）**：
   - `inspect_terminology.py`（Step 1）：解析 `input.json` 及关联材料，统计 `source_id` 与去重 `work_id`（自动识别同论文多入口）、扫描旧表基础异常并枚举 `change_requests`。
   - `precheck_candidates.py`（Step 1.5，v2 新增核心提效与纠错引擎）：
     - `audit` 模式：逐条预审旧表与旧证据，直接输出 5 类精准缺陷清单与修复建议：① 非原文转述/不存在的 `quote`（附带真实摘录对照）；② 仅出现关键词（如 `关键词：...`）却误标 `support_type=definition` 或 `status=collected`；③ 同一 `work_id` 多入口伪独立证据警告；④ 缺失 `usage_boundary`/`aliases`/`locator` 或非法 `support_type`；⑤ 可疑概念强行合并与中英错配（`concept_mismatch`）警告。
     - `build` 模式：自动扫描 `sources.json` 全部 `excerpts`，按中英文括号配对（如 `比表面积 (specific surface area, SSA)`）、英文缩写模式与冒号定义句式，直接生成带精确 `source_id`/`excerpt_id`/`verbatim quote`/`locator` 的候选术语草案，杜绝人工抄错引文或编造定位。
     - `maintain` 模式：结合旧表预审并自动解析 `change_requests`，生成带 `before`/`after` 骨架与 `merged_into` 去向的变更模板，确保旧 `term_id` 零丢失。
   - `build_outputs.py`（Step 3）：将候选草案落盘为标准 UTF-8 的 7 个文件，并在 `<output_dir>/raw/` 自动保存原始输出快照；支持**双路径安全对齐**（当 `--output-dir` 如 `/app/output` 与 `input.json["output_directory"]` 如 `outputs/C01` 不同且目标为安全可写相对路径时，自动镜像 7 个文件与 `raw/` 至双路径，只读挂载时优雅降级记录 `skipped_readonly`）；空 `pending`/`changes` 仍保留合法空数组 JSON，严禁覆盖 `materials/`。
   - `verify_terminology.py`（Step 4）：强确定性自检门控（PASS 返回 `0`，FAIL 返回 `1`），精准区分**阻断型错误（FAIL）**与**提示型建议（WARN）**：
     - 阻断型校验：7 文件完整性与严格无 `NaN` JSON、10 必需字段与合法 `status`、拦截已收录条目为空或明确占位符（如 `TBD`/`TODO`/`待定`/`待核对`）的 `usage_boundary`（放行 `<2 nm` 等简短精确学术边界）、**原文短引文零编造校验**（NFKC + 空白规范化子串比对）、引用完整性与 `support_type`、`audit`/`maintain` 旧 `term_id` 保留与 `before`/`after`（及合并 `merged_into`）、`raw/` 快照及 `run-log.json` 网络策略一致性；
     - 非阻断型提示（`WARN`，不阻断 `result.json` 产出）：`sources.json` 缺失 `read_scope`、原始索引中未提供对应摘录 ID，或 `summary.md` 缺少建议段落。
   - `write_result.py`（Step 5）：核实全部交付文件与 `raw/` 均存在且非空后，以 `allow_nan=False` 生成符合 `/input/case.json` `output_contract` 的 `/app/output/result.json`，并准确记录 `output_directory`、`declared_output_directory`、`mirror_directory` 与 `mirror_status`。
4. **复用到新案例**：只需提供符合 `writing25-input@1.0` 的新领域 `input.json` 与 `sources.json`（及可选旧表/变更请求），按 `SKILL.md` Step 0 → Step 5 执行即可，无需修改任何脚本代码。

---

## 好效果

本地 Python 3.13 测试使用代码中可复现的离线夹具和人工编写的草稿，`pytest -v` 共通过 19 项。

- 审计（C01）覆盖重复词形、孔容中英错配、转述冒充引文、定位缺失与无文献依据的旧笔记。故障注入测试逐个验证四种硬错误会被拦截，包括非原文引文、断链、非法证据类型与旧 ID 静默删除。
- 建表（C02）检查原文候选、定位字段与七项交付。手写干净夹具含 5 个收录项、1 个待补证项与 8 条可核对引文。人为加入转述和断链的复制版被校验器拒绝。另一测试确认改写输出摘录和引文两份文本仍会因不符冻结原文而失败。
- 维护（C03）使用六项变更请求检查变更骨架、旧 ID、合并去向与同论文多入口。同一摘录可支撑多个术语，每个概念使用各自的证据记录。测试确认引用另一概念的记录会被拦截。
- 脚本通过双路径落盘、简短有效科学边界、缺文件等回归测试。含补充对照和复核词库的 `skill/` 共 50 个 UTF-8 文本文件，脚本仅依赖标准库。
- 正则候选可能遗漏跨句和非标准用法。离线材料缺少足够证据时，仍需结合实际语境判定并记录待补证原因。

### 自备公开补充建表任务

[实验说明、冻结输入和原始运行记录](examples/c02-open-study/README.md)随包提供。本例使用自备来源卡，官方 C02 公开下载包中缺少其输入引用的文献材料。两组以独立 Codex CLI 会话使用同一模型、输入、工具和预算，Skill 组另获得 `e3a6c07` 的 Skill。归档保留实际术语表、待补证表、逐条引文、运行记录和双组评分方法。

两组均收录 6 条、待补证 1 条，均有 17/17 条引文匹配冻结索引，均无断链。基础组耗时 107.134 秒、调用工具 5 次，Skill 组耗时 118.577 秒、调用工具 7 次。本对样本未观测到质量或效率净增益，尚无官方模型与固定材料的同条件复跑结果。

归档后用本 Skill 的交付校验器重查原始产物。Skill 组通过且无警告，基础组的运行记录缺少该校验器要求的 `network_policy` 字段。这项结构校验与预先冻结的双组评分分开记录。

[供复用的复核词库](examples/c02-open-study/curated/README.md)由整理 Agent 在配对实验后单独修订，共 4 条收录、3 条待补证。逐项变更和证据关联在词库索引中可查。这次复核未计入配对实验指标。
