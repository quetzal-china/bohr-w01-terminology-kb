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
- **任务价值**：科研写作中的术语误译（如将“总孔容”误配为 `specific surface area`）与概念混用（如将“孔径分布”与单一“孔宽”混为一谈）往往源于缺乏可回查原文证据与版本溯源机制。将术语整理流程固化为“基线诊断 → 确定性预审与原文候选抽取 → 规则约束推理 → 标准化落盘 → 零编造确定性门控 → 契约输出”的闭环，可大幅压缩 Agent 推理轮次并杜绝幻觉引文。

---

## 好作品

本 Skill 全部采用 **Python 标准库**（零外部依赖，严禁 `cv2`），通过清晰的职责分层将推理与确定性校验解耦：

1. **入口规范 `SKILL.md`**（130 行，合法 YAML frontmatter）：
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
   - `verify_terminology.py`（Step 4）：强确定性自检门控（PASS 返回 `0`，FAIL 返回 `1`），校验 7 文件完整性与严格无 `NaN` JSON、10 必需字段与合法 `status`、已收录条目 `usage_boundary` 实质性（拒绝空值或“待核对/通用/TBD”占位符）、**原文短引文零编造校验**（NFKC + 空白规范化子串比对）、`sources.json` 每条文献的实际阅读范围（`read_scope`/`reading_scope`）、引用完整性与 `support_type`、`audit`/`maintain` 旧 `term_id` 保留与 `changes.json` 完整 8 字段（`change_id`/`action`/`term_id`/`before`/`after`/`reason`/`evidence_ids`/`actor` 及 `merged_into`）、`raw/` 快照、`run-log.json` 网络策略及 `summary.md` 关键段落完整性。
   - `write_result.py`（Step 5）：核实全部交付文件与 `raw/` 均存在且非空后，以 `allow_nan=False` 生成符合 `/input/case.json` `output_contract` 的 `/app/output/result.json`，并准确记录 `output_directory`、`declared_output_directory`、`mirror_directory` 与 `mirror_status`。
4. **复用到新案例**：只需提供符合 `writing25-input@1.0` 的新领域 `input.json` 与 `sources.json`（及可选旧表/变更请求），按 `SKILL.md` Step 0 → Step 5 执行即可，无需修改任何脚本代码。

---

## 好效果

我们在本地 Python 3.13 虚拟环境（`PYTHONDONTWRITEBYTECODE=1`）下对本 Skill 完成了端到端测试、Step 1.5 专项测试、可复现的基线 vs Skill 消融对照验证以及打包合规检查（以下全部为本次真实运行数据，不编造任何未执行的基准分）：

1. **三模式端到端闭环验证（`tests/test_w01.py`，`pytest -v` 15/15 全部通过，总耗时 1.81s）**：
   - **C01（`audit`）**：构建含 7 条旧表条目（单复数重复 `micropore`/`micropores`、`总孔容` 错配 `specific surface area`、编者转述冒充原文、缺失 `locator` 与无文献来源旧笔记）的离线情景；全链路 `inspect` → `build_outputs` → `verify_terminology`（PASS）→ `write_result` 耗时 0.10s。
   - **C02（`build`）**：从离线文献摘录建表，5 条证据充分术语收录进 `terms.json`，1 条仅见关键词/全文受限术语路由进 `pending.json`（不凑数），`changes.json` 保留合法空数组，全链路耗时 0.08s。
   - **C03（`maintain`）**：沿用旧表并加载 6 项变更请求（含同论文多入口 `work_id=W01` 识别、重复词形合并记录 `merged_into`、中英错配修复、全文 `access_failed` 诚实转入待补证），旧 `term_id` 零丢失，全链路耗时 0.11s。
2. **Step 1.5（`precheck_candidates.py`）三模式专项验证**：
   - `test_precheck_audit_detects_all_five_defect_classes`：一次运行检出全部 5 类预审缺陷（非原文转述、关键词冒充定义、同 `work_id` 重复证据、缺失 `usage_boundary`、概念错配/误并）；
   - `test_precheck_build_extracts_verbatim_candidates`：自动抽取 ≥5 条候选术语，所有抽取 `quote` 经核验 100% 为 `sources.json` 原文精确子串且均含有效 `locator`；
   - `test_precheck_maintain_builds_change_skeleton`：完整保留 7 个旧 `term_id`，为 6 项 `change_requests` 自动生成 `before`/`after` 骨架并识别 `T002 -> T001` 合并去向。
3. **可复现消融对照实验（`test_baseline_vs_skill_ablation_interception`，耗时 0.20s，`sys.modules["cv2"] = None`）**：
   - **无脚本直出基线对照**：在同输入 `C01_ABLATION` 上构造 4 类无脚本直出常见错误（① 编者转述冒充原文 `quote`；② 断链 `evidence_id`；③ 非法 `support_type`；④ `audit` 静默删除旧 `term_id`），无门控基线均会静默漏出（0/4 拦截）；
   - **启用本 Skill（`precheck_candidates.py` + `verify_terminology.py`）**：预审阶段直接检出 ≥4 项旧表缺陷，门控阶段对 4 类注入错误实现 **4/4（100%）精准拦截**，修复后合规草案 **1/1（100%）通过校验**，全组 5 次构建+核验总耗时仅 **0.20s**。
4. **双路径落盘、精细门控与打包合规检查（`tools/pack_check.py`）**：
   - `test_dual_path_output_sync`：验证主目录与 `input.json["output_directory"]` 双路径同步落盘 7 文件与 `raw/`，双目录均通过 `verify_terminology.py`，`result.json` 准确记录 `mirror_status="synced"`；
   - `test_rejects_placeholder_usage_boundary_and_missing_read_scope`：验证 `verify_terminology.py` 准确拦截占位符 `usage_boundary`（如 `"待核对"`）、缺失 `read_scope` 的文献条目及缺失 `actor` 的变更记录；
   - 全部 5 个脚本在 `sys.modules["cv2"] = None` 下零报错通过；缺失交付文件时 `write_result.py` 准确返回退出码 1；
   - `pack_check.py` 通过：`PACK_CHECK PASS: 9 text files in skill/, SKILL.md=130 lines, stdlib-only, 0 issues.`（确认 `skill/` 内零 `__pycache__`/`.pyc`/二进制文件、无密钥泄露）。
5. **已知限制**：
   - 上述消融实验为针对常见 4 类结构/溯源缺陷的脚本级可控对照，尚未提交真实 LLM 在同等预算下的外部对比跑分，因此不声称超出本测试范围的端到端大模型增益分值；
   - `precheck_candidates.py` 的正则抽取覆盖中英括号配对、英文缩写与冒号定义句式，遇到非标准句式或跨句隐式定义时仍需结合 Agent 在 Step 2 的语义推理补充；
   - 离线环境下遇到 `access_failed` 或仅含摘要/关键词的文献时，相关条目仍须诚实留在 `pending.json` 等待补充全文证据。
