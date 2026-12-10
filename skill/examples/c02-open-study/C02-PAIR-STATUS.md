# W01 C02 对照实验核验

以 `playground task download --challenge-id challenge-4ca18f1d --out <DIR>` 重新下载官方公开任务。Wenyon 数据集 `paper2arm-task-challenge-4ca18f1d-03d28a89@1` 中只有公开清单、三个案例 input.json 和三个公共说明。C02 input.json 的 SHA-256 为 `1f0edc8eb90c68ed8f4c8d203fd4f67b8603975606e77035d7264f2b2004818d`，其 source_index 指向 `materials/sources.json`。下载包和公开资源清单均无此文件，也无题面列出的 brief.json 或 source-cards/。附官方公开清单，SHA-256 为 `d02a85d02c3bd5cecb028abb3bca26e9f29e6ad2089574af3d3ea6f4b46c32ac`。

原 v4 C02 测试（faa7029 的 tests/test_w01.py）从测试编写的合规草案派生错误草案，随后记录结构/脚本门控结果。可以验证已注入的缺陷是否被门控检出。质量、效率和增益可验证性（R05–R07）需要实际的基础 Agent 和 Skill Agent 成对运行，本次缺少完整公开 C02 输入，未运行该成对实验。

完整输入可用时，冻结所有输入与公共指令的散列，给两个独立会话相同的 C02 输入、任务说明、模型版本、工具能力、网络限制和预算（参考输入标注每组最多 40 Agent 步、20 分钟）。仅一个会话获得待验 Skill。封存两臂原始落盘输出和工具调用记录，再以同一套规则检查原文引文与定位、证据链接、概念定义及边界、待补证决策。速度、步骤和返工次数按真实运行日志报告，质量和效率分别比较。任一臂遇到平台故障须保留中断原因并按同一条件重跑。两臂均不接收参考输出。
