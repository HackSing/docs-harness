# 收尾记录：stop-hook-orca-codex-dsh

## 改动路径

- `.docs-harness/reports/2026-12-18-stop-hook-orca-codex-dsh.md`
- `docs/CODEMAP.md`
- `package.json`
- `scripts/dsh_root_cause_plugin.mjs`
- `scripts/harness.py`
- `scripts/host_hook_targets.py`
- `scripts/host_hooks.py`
- `scripts/plan_root_cause_hook.py`
- `tests/harness_test_base.py`
- `tests/test_host_hooks.py`
- `tests/test_plan_root_cause_hook.py`

## 验证命令与退出码

- `python -X utf8 -m unittest discover -s tests -p "test_*hook*.py" -v` -> 退出码 0（59 项测试中 57 通过、2 项 Windows 非适用项跳过；同时覆盖 v2.46.4 防误触发回归与 Orca/Codex/DSH 扩面回归）
- `python -X utf8 -m unittest tests/test_release_version_sync.py -v` -> 退出码 0（1/1 通过，版本 2.46.4 一致）
- `python -X utf8 -m unittest tests/test_project_install.py tests/test_project_upgrade.py tests/test_checklist_check.py tests/test_eval_cli_cases.py -v` -> 退出码 0（69 项通过、3 项环境跳过；修复 `MANAGED_MODULE_RELATIVE_FILES` 漏登 `host_hook_targets.py` 与 `dsh_root_cause_plugin.mjs` 导致的下游安装导入失败）
- `python -X utf8 scripts/harness.py self-test --target . --json` -> 退出码 0（`2.46.4`，11/11 passed）
- `python -X utf8 scripts/harness.py assets-check --target . --json` -> 退出码 0（违规 0 条，结构评估警告 5 条见下方说明）
- 本机安装与幂等校验（`host_hooks.install_host_hook('antigravity'|'codex'|'deepseek-harness')` 同步全局 `~/.docs-harness/hooks/plan_root_cause_hook.py` 与 `~/.dsh/docs-harness/stop-hook-plugin.mjs` 并校验哈希一致）-> 退出码 0

## 验证层级

- focused_test
- regression_test
- local_runtime

## 未覆盖项

- 尚未在新开的真实 Codex / DeepSeek Harness 交互式会话里做端到端自然对话实测（需新开会话或重启 dsh 后自然生效；已在节点进程与 Python 子进程实测协议、信任哈希与插件路由闭环）

## 编码质量与复用自查

- **是否引入重复逻辑及依据**：否；DSH 原生插件仅负责读取内存态当前轮事件并委托同一份 `scripts/plan_root_cause_hook.py` 执行全部判定、Orca 管家豁免与防循环兜底；Codex 与 DSH 宿主配置辅助统一收敛至 `scripts/host_hook_targets.py` 并复用 `managed_assets.atomic_write_text`；rebase 合并 v2.46.4 时将 `NEGATED_PROPOSAL_ACTION_RE` 直接合入 `_has_proposal_content`，与 `_strip_quoted_mentions`、`_is_completed_delivery_reply` 及 `_iter_numbered_choice_windows` 共用单一判定路径
- **新增抽象各自的职责**：`scripts/dsh_root_cause_plugin.mjs` 负责 DSH 零依赖原生 Cordis `agent/turn-stopping` 接入与 `agent.steer` 触发；`scripts/host_hook_targets.py` 负责 Codex 信任哈希同步（`config.toml`）与 DSH 原生插件落盘及 `cordis.patch.yml` 安全补丁合入
- **结构评估说明（5 条 `structure.size` WARN）**：`scripts/plan_root_cause_hook.py`（681 行，含 `_extract_turn_summary` 61 行与 `evaluate_stop` 66 行）需保持单文件零本地依赖以便直接复制到全局 `~/.docs-harness/hooks/` 运行，职责单一故保留；`scripts/host_hooks.py`（605 行）与 `tests/test_host_hooks.py`（648 行）已将 Codex/DSH 目标配置抽至 `scripts/host_hook_targets.py`，微超阈值但内聚清晰，暂不做机械拆分
