# 收尾记录：运行态证据包体验优化（`runtime init`、`mobile_ui`、同尺寸分主题、C 级 UI 轻量校验与 `report check` 正则兼容）

- 日期：2026-12-02
- 验证层级：`focused_test`、`repository_full_test`、`local_runtime`、`package_or_install`
- 进度清单：`.docs-harness/tasks/runtime-ux-optimization.md`（`checklist check` 退出码：0）
- 运行态证据包：`.docs-harness/runtime/runtime-ux-optimization/packet.json`（`runtime check` 退出码：0）
- 前台/后台验证说明：全程在后台进程执行单测、全量单测、资产检查、打包检查、dsh-plugin 校验与隔离临时目录 CLI 走查，未弹出任何可见窗口、弹窗或抢夺焦点。

## 改动路径

- `scripts/runtime_packet.py`（543 行 ≤ 600 行）：
  - `SURFACES`、`UI_SURFACES`、`REQUIRED_STATES`、`REQUIRED_DATA` 新增 `mobile_ui`；
  - 新增 `VIEWPORT_OPTIONAL_FIELDS = ("theme",)`、`ALLOWED_VIEWPORT_FIELDS`、`VIEWPORT_THEMES = ("light", "dark")` 与 `validate_viewport_identity()`；
  - 新增 C 级局部 UI 轻量真源常量与选择器：`SIMPLE_UI_FIELDS`、`SIMPLE_UI_CHECK_GROUPS`、`SIMPLE_UI_REQUIRED_STATES`、`SIMPLE_UI_REQUIRED_DATA`、`is_simple_ui()`、`required_states_for()`、`required_data_for()`、`ui_check_groups_for()`；
  - 补全 `RUNTIME_PACKET_EXAMPLE`（`runtime --help` 输出），完整展示 `runtime init`、UI 4 组 4 键对象、可选 `theme`、`defects`/`no_defect_rationale` 互斥约束、`iterations[].status` 枚举与 C 级轻量 UI 规则。
- `scripts/runtime_init.py`（新增受管模块，246 行 ≤ 600 行）：实现 `build_packet_skeleton()` 与 `init_runtime_packet()`，所有字段、状态组、数据场景、UI 检查组与枚举严格派生自 `runtime_packet` 常量，按 `risk` 自动落盘至 `docs/runtime-verification/<task>/packet.json` 或 `.docs-harness/runtime/<task>/packet.json` 并自动创建 `evidence/` 目录，默认拒绝静默覆盖（需 `--force`）。
- `scripts/runtime_check.py`（597 行 ≤ 600 行）：
  - 放宽 `_validate_packet_location`：无 `acceptance_ref` 的本地 UI 包允许 `risk=simple`，带 `acceptance_ref` 的 UI 包仍拦截；
  - `_validate_states`、`_validate_data`、`_validate_ui`、`_validate_ui_details`、`_validate_probes` 联动接入 `is_simple_ui` 轻量门槛（≥1 流程、≥1 视口截图、`visual_checks`+`copy_checks`、`success`+`error` 状态、`realistic`+`empty` 数据、≥1 对抗探测）；
  - `_validate_ui_details` 接入 `validate_viewport_identity()`，满足 ≥2 不同尺寸前提下允许按 `(size, theme)` 拆分明暗主题，单尺寸拆主题或同尺寸混写无 `theme` 仍拒绝。
- `scripts/report_check.py`：放宽 `_EXIT` 正则，兼容 ``退出码 `0` ``、``退出码：`0` ``、`**退出码**: 0`、`exit 0` 等 Markdown 反引号与加粗写法。
- `scripts/cli_support.py`：`_ACTION_FLAGS` 注册 `("runtime", "check")` 与 `("runtime", "init")`，拒绝跨 action 误传参数。
- `scripts/harness.py`：`MANAGED_MODULE_RELATIVE_FILES` 登记 `runtime_init.py`；`add_runtime_parser` 与 `command_runtime` 接入 `runtime init`（`--task`/`--surface`/`--risk`/`--mock`/`--acceptance-ref`/`--force`）。
- `package.json`：`files` 清单登记 `scripts/runtime_init.py`。
- `dsh-plugin/scripts/verify-package.mjs`：`REQUIRED_FILES` 登记 `vendor/harness/scripts/runtime_check.py`、`runtime_init.py`、`runtime_packet.py`。
- `scripts/agent_prompt.md` 与 `AGENTS.md`：更新运行态质量门一行（引入 `runtime init` 与 C 级局部 UI 微调走 `.docs-harness/runtime/`）；实测渲染后 CRLF 字节数为 17,778 B（≤ `MANAGED_PROMPT_MAX_BYTES`=18,000 B，余量 222 B）。
- `docs/runtime-verification/README.md`、`docs/contracts.md`（§4b、§7）、`docs/CODEMAP.md`：同步新命令、`mobile_ui`、`theme` 视口、C 级 UI 分级与 `scripts/runtime_init.py` 模块索引。
- `tests/harness_test_base.py`、`tests/test_runtime_init.py`（新增，254 行）、`tests/test_report_check.py`、`tests/test_agent_prompt_verification.py`：补齐全部 6 项验收标准单测与回归测试。

## 搜过什么与收尾自查

- **搜过什么**：检索 `scripts/runtime_packet.py`、`scripts/runtime_check.py`、`scripts/report_check.py`、`scripts/cli_support.py`、`scripts/harness.py`、`scripts/asset_checks.py`、`scripts/structure_check.py`、`scripts/agent_prompt.md`、`AGENTS.md`、`docs/contracts.md`、`docs/runtime-verification/README.md`、`docs/CODEMAP.md`、`package.json`、`dsh-plugin/scripts/{seed-vendor,verify-package}.mjs`、`tests/{harness_test_base,test_runtime_check,test_report_check,test_cli_surface,test_agent_prompt_verification}.py`。
- **根因自检**：① 规则与校验器全落在状态所有者层（`runtime_packet.py` 单一真源常量 → `runtime_init.py` 与 `runtime_check.py` 共享）；② 原有 5 处摩擦点及 P1-2 下游校验冲突全部消除；③ 无多余改动；④ 无无证据兜底分支。
- **体量评估**：`scripts/runtime_check.py`（597 行）、`scripts/runtime_packet.py`（543 行）、`scripts/runtime_init.py`（246 行）、`tests/test_runtime_init.py`（254 行）均低于 600 行文件红线与 60 行函数红线，`structure check` 0 WARN。
1. **本次是否引入了重复逻辑？**
   没有。`required_states_for`、`required_data_for`、`ui_check_groups_for`、`is_simple_ui`、`UI_CHECK_KEYS`、`SURFACES`、`SEVERITIES`、`PROBE_INTENTS`、`VIEWPORT_THEMES` 全部以 `scripts/runtime_packet.py` 为单一真源，同时驱动 `runtime_check.py` 与 `runtime_init.py`，未维护第二套硬编码模板。
2. **本次新增抽象各自的职责是什么？**
   - `scripts/runtime_init.py`（`build_packet_skeleton`、`init_runtime_packet`）：隔离“证据包骨架生成与原子落盘”职责，保持 `runtime_check.py` 专注只读校验且不突破 600 行红线。
   - `validate_viewport_identity`（`scripts/runtime_packet.py`）：集中校验视口 `name`/`size`/`theme` 与 `(size, theme)` 互斥规则。
   - `is_simple_ui` / `required_states_for` / `required_data_for` / `ui_check_groups_for`（`scripts/runtime_packet.py`）：统一封装 A/B 级复杂 UI 与 C 级局部 UI 的覆盖矩阵选择，供校验器与骨架生成器复用。

## 验证命令与退出码

- `python -m unittest tests.test_runtime_check tests.test_runtime_init tests.test_report_check tests.test_agent_prompt_verification tests.test_cli_surface` —— 退出码：0（Ran 87 tests, OK, skipped=1；验证层级：`focused_test`）。
- `python -m unittest discover -s tests -p "test_*.py"` —— 退出码：0（Ran 552 tests in 322.662s, OK, skipped=12 为 Windows 无符号链接权限等环境条件跳过；验证层级：`repository_full_test`）。
- `python scripts/harness.py structure check --target . --json` —— 退出码：0（`status=passed`, `warnings=[]`；验证层级：`focused_test`）。
- `python scripts/harness.py assets-check --target . --strict --json` —— 退出码：0（违规 0 条、警告 0 条；验证层级：`focused_test`）。
- `python scripts/harness.py self-test --target . --json` —— 退出码：0（`status=passed`；验证层级：`focused_test`）。
- `python scripts/harness.py checklist check --target . --path .docs-harness/tasks/runtime-ux-optimization.md --json` —— 退出码：0（`status=passed`；验证层级：`focused_test`）。
- `npm pack --dry-run` —— 退出码：0（打包清单包含 `scripts/runtime_init.py`；验证层级：`package_or_install`）。
- `npm --prefix dsh-plugin run seed-vendor && npm --prefix dsh-plugin run extract-block && npm --prefix dsh-plugin run verify` —— 退出码：0（`verify-package: @aiwaretop/dsh-docs-harness is publishable`；验证层级：`package_or_install`）。
- 隔离临时目录 CLI 实测走查 + `python scripts/harness.py runtime check --target . --packet .docs-harness/runtime/runtime-ux-optimization/packet.json --json` —— 退出码：0（`status=passed`, `errors=[]`, `warnings=[]`；证据见 `.docs-harness/runtime/runtime-ux-optimization/evidence/cli-walkthrough.log`；验证层级：`local_runtime`）。
- `python scripts/harness.py report check --target . --path .docs-harness/reports/2026-12-02-runtime-ux-optimization.md --json` —— 退出码：0（`status=passed`）。

## 未覆盖项

- Windows 当前环境缺少 `SeCreateSymbolicLinkPrivilege` 权限，全量测试中有 12 个条件跳过用例（均为既有平台条件跳过，与本次改动无关）。
- 本次未执行版本升级（`release sync`）、未更新 `CHANGELOG.md`，也未执行 `git commit` 或向下游项目（如 `zbuddy-mobile`）同步升级。
