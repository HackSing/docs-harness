# 收尾记录：Docs Harness 2.46.0 全任务两步收尾引擎、截图底座自动探针与防串行读/撞锁规则

## 改动路径

- `.docs-harness/config.json`（刷新 2.46.0 受管模块与模板指纹）
- `AGENTS.md`、`scripts/agent_prompt.md`（同步 2.46.0 受管入口，接入 `report init` 与 `report closeout`）
- `CHANGELOG.md`、`README.md`、`SKILL.md`、`VERSION`、`evals/evals.json`、`package.json`、`plan-templates/**/*.json`（同步 2.46.0 版本真源与发版说明）
- `docs/CODEMAP.md`、`docs/contracts.md`、`docs/downstream.md`（登记 `report_check.py` 与 `design_style_brief.py` 新公开接口、`report init/closeout` 契约，并将 `dispatch`/`suiyi`/`onceright`/`awesome-llm-made-videos`/`content-system` 移出维护中下游清单，维护中收敛为 7 项）
- `scripts/report_check.py`、`scripts/cli_support.py`、`scripts/harness.py`（新增 `report init` 骨架预填与 `report closeout` 一键收尾总检，串联 `report check` + 可选 `runtime check` + `assets-check` + `git status`）
- `scripts/design_style_brief.py`、`scripts/runtime_init.py`（新增 `discover_capture_setup` 与 `format_capture_guidance_lines`，零配置自动探测项目离屏截图底座、参考样例与截图触发环境变量，并加入非 UI 弱词脚本内容核验防误报；优化 C 级微调收尾指引）
- `scripts/host_plugins.py`、`scripts/host_rules.py`（升级受管 `agy-fast` 个人规则与 Antigravity 全局规则：防短文件切段、写测试前批量读齐依赖、防 SDK/构建锁并发、长对话不重复读已委派截图、视觉审查 JSON 直通、C 级本地包精炼边界与全任务两步收尾铁律；已同步刷新本机规则）
- `tests/test_report_check.py`、`tests/test_runtime_init.py`、`tests/test_host_plugins.py`、`tests/test_host_hooks.py`（补齐对应回归测试）

## 验证命令与退出码

- 全仓库 44 个 Python 测试模块分片回归（共 604 项测试，含 12 项 Windows 无 symlink 权限预期跳过）：
  - `shard 1`（174 tests, skipped=4）-> 退出码 `0`
  - `shard 2`（123 tests, skipped=1）-> 退出码 `0`
  - `shard 3a`（36 tests）-> 退出码 `0`
  - `shard 3b1`（43 tests, skipped=1）-> 退出码 `0`
  - `shard 3b2`（103 tests, skipped=3）-> 退出码 `0`
  - `shard 4`（125 tests, skipped=3）-> 退出码 `0`
- `python scripts/harness.py release sync --target . --strict --json` -> 退出码 `0`
- `python scripts/harness.py assets-check --target . --strict --json` -> 退出码 `0`（违规 0 条、警告 0 条）
- `python scripts/harness.py structure check --target . --json` -> 退出码 `0`（0 failures, 0 warnings）
- `python scripts/harness.py self-test --target . --json` -> 退出码 `0`
- `cd dsh-plugin; npm run extract-block; npm run verify` -> 退出码 `0`（`@aiwaretop/dsh-docs-harness is publishable`）
- `npm pack --dry-run` -> 退出码 `0`
- 真实仓库只读探针实测 `discover_capture_setup` -> 退出码 `0`（`zbuddy-mobile` 51.9ms 零配置命中 `runtime_capture.dart` + 2 份样例 + `CAPTURE_RUNTIME_EVIDENCE`；`zbuddy-desktop` 7.2ms 精准排除非 UI 抓包脚本）
- `python scripts/harness.py report init --target . --path .docs-harness/reports/2026-12-08-agy-fast-local-read-batch-rules.md --force --json` -> 退出码 `0`（自动预填 30 条改动路径）
- `python scripts/harness.py report closeout --target . --path .docs-harness/reports/2026-12-08-agy-fast-local-read-batch-rules.md --strict --json` -> 退出码 `0`

## 验证层级

- `focused_test`（`test_report_check.py`、`test_runtime_init.py`、`test_runtime_check.py`、`test_host_plugins.py`、`test_host_hooks.py`、`test_agent_prompt_verification.py`、`test_agent_prompt_format.py`、`test_release_version_sync.py`、`test_image_probe.py`）
- `repository_full_test`（全仓 44 个 Python 测试模块 604 项回归 + `release sync --strict` + `assets-check --strict` + `structure check` + `self-test`）
- `package_or_install`（`npm pack --dry-run`、`dsh-plugin` `extract-block` & `verify`、本机 Antigravity 全局规则与 `agy-fast` 个人规则幂等同步）
- `local_runtime`（对 `zbuddy-mobile`、`zbuddy-desktop` 真实仓库执行只读探针实测，并在本仓实跑 `report init` 与 `report closeout --strict`）

## 未覆盖项

- `dsh-plugin` 的 Node 单元测试（`cd dsh-plugin && npm test`）因本机未安装 `dsh-plugin/node_modules`（缺少 `esbuild`）未运行；本次未改动 `dsh-plugin/src/` 业务代码，已验证 `extract-block` 与 `verify` 通过。
- 本次已完成 2.46.0 本地开发与全量验证，尚未执行 git commit/tag/push 以及 7 个维护中下游项目的批量同步升级（待用户确认后执行）。

## 编码质量与复用自查

- **是否引入重复逻辑及依据**：否。`report closeout` 直接复用既有 `check_report`、`check_packet` 与 `command_assets_check` 校验器；`report init` 复用 `managed_assets.atomic_write_text`；截图探针复用 `design_style_brief.py` 既有 `_IGNORED_DIRS` 与有界遍历结构；宿主规则更新直接维护单一真源 `host_rules.py` 与 `host_plugins.py`。
- **新增抽象各自的职责**：未新增独立模块文件。在 `scripts/report_check.py` 新增 `init_report_skeleton`（收尾报告自动预填）、`run_closeout_check`（一键收尾总检聚合）与 `run_report_command`（CLI 分发，保持控制器 `command_report` ≤15 行）；在 `scripts/design_style_brief.py` 新增 `discover_capture_setup`（截图底座/样例/环境变量有界探针）与 `format_capture_guidance_lines`（写入设计简报）。
