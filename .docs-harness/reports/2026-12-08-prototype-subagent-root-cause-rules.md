# 收尾记录：prototype-subagent-root-cause-rules（Docs Harness 2.46.1 发布）

## 改动路径

- 规则与受管入口：`scripts/host_rules.py`、`scripts/agent_prompt.md`、`AGENTS.md`、`docs/output-format-ladder.md`
- 2.46.1 版本与发布同步：`VERSION`、`scripts/harness.py`、`CHANGELOG.md`、`README.md`、`SKILL.md`、`package.json`、`evals/evals.json`、`plan-templates/levels/*.json`、`plan-templates/profiles/*.json`、`.docs-harness/config.json`
- 回归测试：`tests/test_host_hooks.py`、`tests/test_agent_prompt_format.py`、`tests/test_agent_prompt_verification.py`
- 本机用户级受管规则刷新：`~/.gemini/config/rules/docs-harness-antigravity-subagents.md`、`~/.gemini/config/rules/docs-harness-output-rules.md`

## 验证命令与退出码

- `python -m unittest` 全仓分片回归（全部 44 个测试模块，`shard-0` 174 + `shard-1` 123 + `shard-2a` 36 + `shard-2b1` 43 + `shard-2b2` 103 + `shard-3` 125 = 604 项，12 项 Windows 无 symlink 权限跳过）-> 退出码 `0`
- `python scripts/harness.py release sync --target . --strict --json` -> 退出码 `0`（6 处版本真源与 `CHANGELOG.md` 顶部均为 `2.46.1`）
- `python scripts/harness.py self-test --json` -> 退出码 `0`（`status="passed"`）
- `npm --prefix dsh-plugin run extract-block` + `npm --prefix dsh-plugin run verify` -> 退出码 `0`（`@aiwaretop/dsh-docs-harness is publishable`）
- `npm pack --dry-run` -> 退出码 `0`
- 本机全局规则刷新验证（`host_rules.install_host_rules('antigravity', Path.home())` 与读回核验）-> 退出码 `0`（两条新规则均已落盘生效）
- `python scripts/harness.py report closeout --target . --path .docs-harness/reports/2026-12-08-prototype-subagent-root-cause-rules.md --strict --json` -> 退出码 `0`

## 验证层级

- `repository_full_test`（全仓 44 个测试模块 604 项回归，发版入口要求）
- `package_or_install`（`release sync --strict`、`dsh-plugin extract-block & verify`、`npm pack --dry-run` 与本机 Antigravity 全局规则刷新核验；全程后台无头执行，前台持续时长 0 秒）

## 未覆盖项

- `dsh-plugin` Node 单元测试（本机未装 `dsh-plugin/node_modules`，且本次未改动 `dsh-plugin/src`）
- 7 个维护中下游项目批量升级随后单独执行并登记至 `docs/downstream.md`
- 规则对真实多子智能体大型任务的实际提速幅度需在下一次实战中检验

## 编码质量与复用自查

- **是否引入重复逻辑及依据**：否；直接复用既有 `scripts/host_rules.py` 的 `ANTIGRAVITY_SUBAGENTS_RULE_CONTENT`、`OUTPUT_RULES_CONTENT` 受管宿主规则体系与 `scripts/agent_prompt.md` 全宿主受管入口，未新增脚本文件或第二套规则机制，且同步刷新了唯一快照 `docs/output-format-ladder.md` 与 `AGENTS.md` 受管区块。
- **新增抽象各自的职责**：无新增抽象或公开接口（无需更新 `docs/CODEMAP.md`）。

## 根因自检结论

- ① 是否落在状态所有者层而非消费者补丁：是，规则落在源头受管定义层（`scripts/host_rules.py` 与 `scripts/agent_prompt.md`），通过任务书与原型生成源头约束解决问题，避免在各项目下游零散打补丁。
- ② 影响面是否全消除：已覆盖两大根因（原型整写污染主上下文、并发子智能体重复冷启动与跨路抢锁）；单工具调用内命令自动串行化属外部 `agy-fast` 插件层职责，已在任务书分工中规避并发重测。
- ③ 删掉某改动后修复是否仍成立：否，宿主规则与通用入口精炼句各司其职（Antigravity 细则 0 占预算 + 跨宿主兜底）。
- ④ 有无拿不出可达证据的新增兜底/重试/兼容分支：无。
