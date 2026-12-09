# 收尾记录：stop-hook-closeout-false-positive（Docs Harness 2.46.4 发布）

- 前台/后台验证说明：全程在后台非交互进程执行全量分片单测、回放校验、发版门禁与本机钩子刷新，未弹出任何可见窗口或弹窗，未抢夺用户焦点，前台持续时长 0 秒。

## 改动路径

- 防治标 Stop Hook 与测试：`scripts/plan_root_cause_hook.py`、`tests/test_plan_root_cause_hook.py`
- 2.46.4 版本与发布同步：`VERSION`、`scripts/harness.py`、`CHANGELOG.md`、`README.md`、`SKILL.md`、`AGENTS.md`、`package.json`、`evals/evals.json`、`plan-templates/levels/*.json`、`plan-templates/profiles/*.json`、`.docs-harness/config.json`
- 本机用户级全局 Hook 刷新：`~/.docs-harness/hooks/plan_root_cause_hook.py`
- 收尾记录：`.docs-harness/reports/2026-12-09-stop-hook-closeout-false-positive.md`

## 验证命令与退出码

- 全仓 4 分片单元测试（`ut-shard-0` 221 + `ut-shard-1` 161 + `ut-shard-2` 129 [skipped=2] + `ut-shard-3` 101 = 612 项回归全部通过）-> 退出码 `0`
- 本会话真实 `transcript.jsonl` 前 3 轮回放验证（含原第 2 轮 CLI 执行收尾与原第 3 轮纯解释问答）-> 退出码 `0`（3/3 `ALLOW`）
- `python3 scripts/harness.py release sync --target . --strict --json` -> 退出码 `0`（6 处版本真源与 `CHANGELOG.md` 顶部均为 `2.46.4`）
- `python3 scripts/harness.py self-test --json` + `python3 scripts/harness.py assets-check --target . --strict --json` -> 退出码 `0`（0 违规、0 警告）
- `npm pack --dry-run --json` + `npm --prefix dsh-plugin run extract-block` + `npm --prefix dsh-plugin run verify` -> 退出码 `0`（`@aiwaretop/dsh-docs-harness is publishable`）
- 本机用户级钩子刷新与 SHA-256 核验（`src=aa821b31a991`, `dst=aa821b31a991`）-> 退出码 `0`
- `python3 scripts/harness.py report closeout --target . --path .docs-harness/reports/2026-12-09-stop-hook-closeout-false-positive.md --strict --json` -> 退出码 `0`

## 验证层级

- `repository_full_test`（全仓 46 个测试模块 612 项回归，发版入口要求）
- `local_runtime`（`self-test`、真实会话 3 轮日志回放、`assets-check --strict`、`report closeout --strict`）
- `package_or_install`（`release sync --strict`、`npm pack --dry-run`、`dsh-plugin extract-block & verify`、本机全局 Stop Hook 刷新）

## 未覆盖项

- `dsh-plugin` Node 单元测试（本机未改动 `dsh-plugin/src`，未单独跑其 Node 测试）。
- 7 个维护中下游项目批量升级随后在独立步骤执行并登记至 `docs/downstream.md`。

## 编码质量与复用自查

- **是否引入重复逻辑及依据**：否；统一收拢为 `_is_completed_delivery_reply`、`_strip_quoted_mentions`、`_has_proposal_content` 与 `_iter_numbered_choice_windows` 四个单一职责辅助函数，在有/无 transcript 两条分支复用，并清理了重构后不再使用的 `OPTION_ONE_RE`/`OPTION_TWO_RE` 常量。
- **新增抽象各自的职责**：
  - `_strip_quoted_mentions`：剥离行内代码与直角引号中的元语言举例，防止解释规则本身时误触。
  - `_is_completed_delivery_reply`：识别已完成交付与 Docs Harness 标准四段式收尾汇报，避免把非文件编辑工具完成的任务收尾当成方案初稿。
  - `_iter_numbered_choice_windows`：提取连续编号选项块及前导引导行，将决策引导词限制在选项块局部窗口内。
  - `_has_proposal_content`：判定剥离元语言后的回复正文是否实际给出了修改/修复方案。

## 根因自检结论

- ① 是否落在状态所有者层而非消费者补丁：是，直接修正统一防治标 Stop Hook（`scripts/plan_root_cause_hook.py`）的判定不变量，6 个宿主共享生效。
- ② 影响面是否全消除：是，同时消除了（a）命令行执行完成后的标准四段式收尾误触、（b）用户问句顺带出现「方案」但回复未提方案的误触、（c）跨章节拼接编号列表与远端标题/引用词的误触，且未削弱正例拦截。
- ③ 删掉某改动后修复是否仍成立：否，三处约束（交付/收尾前置排除、提案正文前提、编号块局部窗口+元语言剥离）各对应一类已实测复现的误触发路径，无冗余。
- ④ 有无拿不出可达证据的新增兜底/重试/兼容分支：无；未采用脆弱的 shell 写命令正则白名单。
