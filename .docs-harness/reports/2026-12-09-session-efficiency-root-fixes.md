# 收尾记录：session-efficiency-root-fixes（2.46.3 发布）

## 改动路径

- `scripts/report_check.py`（`run_closeout_check` 复用改动路径/报告/证据包与任务名直接过滤 `related_warnings` 与 `warnings_preview`）
- `scripts/visual_review.py`（分割线以下 `_PROMPT_IRON_RULES` 新增第 4 条二审/三审增量复核铁律，仅重读改动图）
- `scripts/context_budget_hook.py`（新增 Antigravity 轻量 `PreInvocation` 上下文水位提醒钩子，跨 `200k`/`350k` 零 Token `user_markdown` 提醒并压缩重置）
- `scripts/host_hooks.py`（Antigravity 安装/升级联动落盘 `context_budget_hook.py` 与 `hooks.json` 的 `PreInvocation` 配置，尊重 `enabled: false`；收紧冗余换行保持 586 行 ≤ 600 行）
- `scripts/host_plugins.py`（受管 `AGENTS.local.md` 增补「严禁改文件与依赖验证同轮并发」「新合入异步/UI 测试先单套短超时跑通、连败 2 轮停盲插打印通读全链路」「阶段换档/收尾直读 `related_warnings`」）
- `scripts/host_rules.py`（受管 `docs-harness-output-rules.md` 升级多屏/多轮交互原型默认委派可复用子智能体；`docs-harness-antigravity-subagents.md` 补齐共享测试夹具/模拟服务签名与旧回归测试对齐拆路规则；长行用反斜杠续行满足 Python 3.9 tokenizer 511 字节约束）
- 版本发布同步：`VERSION`、`CHANGELOG.md`、`README.md`、`SKILL.md`、`package.json`、`evals/evals.json`、`AGENTS.md`、`.docs-harness/config.json`、`plan-templates/**/*.json`、`scripts/harness.py`、`dsh-plugin/scripts/verify-package.mjs`
- 文档契约：`docs/CODEMAP.md`、`docs/contracts.md`
- 测试：`tests/harness_test_base.py`、`tests/test_report_check.py`、`tests/test_runtime_init.py`、`tests/test_host_plugins.py`、`tests/test_context_budget_hook.py`
- 本机 Antigravity 全局配置同步（未入库）：`~/.docs-harness/hooks/context_budget_hook.py`、`~/.gemini/config/hooks.json`、`~/.gemini/config/rules/docs-harness-antigravity-subagents.md`、`~/.gemini/config/rules/docs-harness-output-rules.md`、`~/.gemini/config/plugins/agy-fast/rules/AGENTS.local.md`

## 验证命令与退出码

- `python -m unittest discover -s tests -p "test_*.py"` -> 首次 609/610 通过（1 处 `test_cli_surface` 指出 `scripts/host_rules.py:118` 超过 Python 3.9 单行 511 字节限制），修复折行后重跑 `python -m unittest tests.test_cli_surface tests.test_context_budget_hook tests.test_host_hooks` -> 退出码 0（全部通过，12 项 Windows 无 symlink 权限按预期跳过）
- `python scripts/harness.py release sync --target . --strict --json` -> 退出码 0
- `python scripts/harness.py assets-check --target . --strict --json` -> 退出码 0（违规 0 条、警告 0 条）
- `python scripts/harness.py self-test --target . --json` -> 退出码 0
- `npm pack --dry-run` -> 退出码 0
- `npm run seed-vendor; npm run extract-block; npm run verify`（`dsh-plugin/`）-> 退出码 0（`verify-package: @aiwaretop/dsh-docs-harness is publishable`）
- 实机命令冒烟：`python -S -X utf8 C:/Users/freed/.docs-harness/hooks/context_budget_hook.py` 喂入真实重会话 `e800be8d` 日志 -> 退出码 0（返回合法 `PreInvocation` `injectSteps`，准确识别 432k tokens 且 `systemMessage` 为空串）
- `python scripts/harness.py report closeout --target . --path .docs-harness/reports/2026-12-09-session-efficiency-root-fixes.md --strict --json` -> 退出码 0

## 验证层级

- `repository_full_test`（全仓 46 个测试模块 610 项回归 + 修复项重跑）+ `package_or_install`（`release sync --strict`、`npm pack --dry-run`、`dsh-plugin` 打包校验）+ `local_runtime`（本机已安装 `context_budget_hook.py` 真日志冒烟与 `report closeout --strict`）

## 未覆盖项

- 真实 Antigravity 新开会话 UI 中 `PreInvocation` 的 `metadata.user_markdown` 渲染效果需在新会话跨过 `200k` 阈值时实际触发确认。
- `dsh-plugin` Node 单元测试（本次未改 `dsh-plugin/src`，仅同步 `verify-package.mjs` 并通过打包校验）；7 个维护中下游项目同步升级紧随本提交单独执行并另行留档。

## 编码质量与复用自查

- **是否引入重复逻辑及依据**：否；`scripts/report_check.py` 直接复用 `asset_checks.preview_warnings` 与单次 `_git_status_lines`；`scripts/host_hooks.py` 通过给 `_ensure_hook_script` 与 `_hook_command_parts` 增加参数复用既有脚本落盘与命令拼装逻辑，未复制代码；新测试放入独立 `tests/test_context_budget_hook.py` 保持 `tests/test_host_hooks.py` 600 行零膨胀。
- **新增抽象各自的职责**：
  - `scripts/context_budget_hook.py`：单一职责——Antigravity `PreInvocation` 上下文水位读取、阈值去重与零 Token 用户横幅输出（`read_latest_context_tokens`、`evaluate_pre_invocation`、`main`）。
  - `scripts/report_check.py` 内部 `_related_warning_needles` / `_filter_related_warnings`：纯函数，将 `assets-check` 全量警告按本次改动路径、报告/证据包与任务名筛选为 `related_warnings`。
- **体量红线评估**：`scripts/host_hooks.py` 清理冗余多行换行后为 586 行（≤ 600 行红线），`assets-check --strict` 0 违规 0 警告。
