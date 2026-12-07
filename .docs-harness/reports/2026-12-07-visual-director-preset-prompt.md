# 收尾记录：Docs Harness 2.44.0 发布 — 前端动工前 7 大分端/场景设计简报、项目设计 Token 探针、产品视觉总监同源盲审与本机 10 个下游项目同步升级

- 日期：2026-12-07
- 发布版本：`2.44.0`（前版：`2.43.0`）
- 验证层级：`focused_test`、`repository_full_test`、`local_runtime`、`package_or_install`
- 进度清单：`.docs-harness/tasks/visual-director-preset-prompt.md`（`checklist check` 退出码：0）
- 运行态证据包：`.docs-harness/runtime/visual-director-preset-prompt/packet.json`（`runtime check` 退出码：0）
- 前台/后台验证说明：全程在后台无头进程执行聚焦单测、全仓单测、dsh-plugin 打包测试、2.44.0 版本同步、资产检查、隔离临时目录 CLI 走查及本机 10 个下游项目批量升级核验，未弹出任何可见窗口、浏览器、图片查看器或弹窗，未抢夺用户焦点，前台持续时长 0 秒。

## 改动路径

- **源仓 `docs-harness`（`2.44.0`）**：
  - `scripts/design_style_brief.py`（新增受管模块，280 行 <= 600 行，单函数 <= 45 行）：沉淀 7 大分端/分场景设计风格预设库 `VISUAL_STYLE_PROFILES`（`ios_hig`、`android_material`、`mobile_adaptive`、`desktop_native`、`web_app`、`cover_editorial`、`illustration_asset`）、按运行面与 `ios/`/`android/` 目录特征自动推断默认风格、有界探测当前项目既有设计 Token 与主题文件（跳过 `node_modules`/`.git`/构建产物），并在动工前生成 `.docs-harness/inputs/<task>-frontend-design-brief.md` 实现前置规范。
  - `scripts/visual_review.py`（新增受管模块，326 行 <= 600 行，单函数 <= 48 行）：生成绑定同源端风格禁区与项目设计 Token 真源的 `.docs-harness/inputs/<task>-visual-director-prompt.md` 盲审任务书；对新建/修改的 `ui.visual_review` 强制校验 `style_profile`、`screenshot_observations`（逐图 >=16 字且禁重复）、`dimension_checks`（6 维逐项 >=12 字且禁跨维复制）、`token_compliance`（端风格及项目 Token 一致性 >=16 字且禁照抄维度观察）并拦截未替换的 `<...>` 骨架占位符；对 Git `HEAD` 存量未触碰旧版 4 字段证据包保持零迁移兼容。
  - `scripts/runtime_init.py`（308 行）、`scripts/runtime_packet.py`（520 行）、`scripts/runtime_check.py`（596 行）、`scripts/cli_support.py`、`scripts/harness.py`：接入 `runtime init --style`、Token 探针、前置设计简报与 `visual_review` 模块，`VERSION` 升至 `"2.44.0"`。
  - `VERSION`、`package.json`、`SKILL.md`、`README.md`、`CHANGELOG.md`、`AGENTS.md`、`scripts/agent_prompt.md`（受管块 CRLF 17,960 B <= 18,000 B）、`evals/evals.json`、`plan-templates/{levels,profiles}/*.json`（8 个模板）、`.docs-harness/config.json`（35 个受管模块指纹刷新）、`dsh-plugin/scripts/verify-package.mjs`、`docs/contracts.md`、`docs/CODEMAP.md`、`docs/runtime-verification/README.md`、`docs/testing.md`：统一同步至 `2.44.0`。
  - `tests/harness_test_base.py`、`tests/test_runtime_check.py`、`tests/test_runtime_init.py`、`tests/test_plan_lifecycle.py`、`tests/test_agent_prompt_verification.py`：补齐 7 大设计风格、iOS/Android 自动推断、Token 探针、前置简报与盲审任务书同源注入、收紧门禁与 Git 存量旧包兼容测试。
- **本机 10 个维护中下游项目同步刷入 `2.44.0`**（暂停维护的 `dsh`、`dsh-buddy` 按 `docs/downstream.md` 约定跳过；均未替下游自动执行 `git commit`）：
  - `D:\Project\ai_study`：`2.40.0` → `2.44.0`（`project diff` 变更 0，`project check` `red=0`，`assets-check --fast` `passed`/0 WARN）
  - `D:\Project\antiwave`：`2.42.0` → `2.44.0`（`project diff` 变更 0，`project check` `red=0`，`assets-check --fast` `passed`/1 WARN）
  - `D:\Project\content-system`：`2.40.0` → `2.44.0`（`project diff` 变更 0，`project check` `red=0`、`yellow=1` 既有 TODO 格式，`assets-check --fast` `passed`/2 WARN）
  - `D:\Project\dispatch`：`2.40.0` → `2.44.0`（`project diff` 变更 0，`project check` `red=0`，`assets-check --fast` `passed`/2 WARN）
  - `D:\Project\memware-cloud`：`2.40.0` → `2.44.0`（`project diff` 变更 0，`project check` `red=0`，`assets-check --fast` `passed`/0 WARN）
  - `D:\Project\opc-skills`：`2.40.0` → `2.44.0`（`project diff` 变更 0，`project check` `red=0`，`assets-check --fast` `passed`/2 WARN）
  - `D:\Project\suiyi`：`2.40.0` → `2.44.0`（`project diff` 变更 0，`project check` `red=0`，`assets-check --fast` `passed`/1 WARN）
  - `D:\Project\zbuddy-desktop`：`2.43.0` → `2.44.0`（`project diff` 变更 0，`project check` `red=0`，77 个存量运行态证据包 `assets-check --fast` `passed`/8 既有 WARN）
  - `D:\Project\zbuddy-mobile`：`2.43.0` → `2.44.0`（`project diff` 变更 0，`project check` `red=0`、`yellow=1` 既有 TODO 格式；工作区存在用户正在进行中的未提交半成品包 `external-agent-workbuddy/packet.json` 尚未写入 `evidence/run.log`，存量历史包 0 报错）
  - `D:\Project\zbuddy-recording-card-sdk`：`2.24.0` → `2.44.0`（跨 20 版平滑升级，`project diff` 变更 0，`project check` `red=0`、`yellow=2` 为 `agents_budget_near_limit` 与既有 TODO 格式，`assets-check --fast` `passed`/11 既有 WARN）

## 搜过什么与编码质量自查

- **搜过什么**：检索了 `scripts/`、`plan-templates/`、`docs/downstream.md`、`CHANGELOG.md`、`README.md`、`SKILL.md`、`package.json`、`dsh-plugin/`、`tests/` 及本机 `D:\Project\*\.docs-harness\config.json`。
- **根因自检**：① 7 套分端/场景风格基因与项目设计 Token 探针集中在 `design_style_brief.py` 状态所有者层，前置简报与完工盲审任务书同源派生；② 直跑复杂 UI 缺审查骨架与 `<...>` 占位符放行漏洞一并消除；③ 无多余改动；④ Git `HEAD` 存量兼容经本机 10 个真实下游仓库（含 `zbuddy-desktop` 77 个历史包与 `zbuddy-mobile` 历史包）实测零误伤。
1. **本次是否引入了重复逻辑？**
   没有。`VISUAL_STYLE_PROFILES`、`VISUAL_STYLE_IDS` 与 `format_token_guidance_lines` 以 `scripts/design_style_brief.py` 为唯一真源，同时驱动 CLI `--style` 枚举、前置简报、产品视觉总监任务书与 `runtime check` 校验器；升级全部通过标准 `release sync` 与 `project upgrade --apply` 执行。
2. **本次新增抽象各自的职责是什么？**
   - `scripts/design_style_brief.py`：管理 7 大分端/场景风格库、默认风格推断、有界设计 Token 探针与动工前《前端设计实现前置规范》生成。
   - `scripts/visual_review.py`：管理同源「产品视觉总监」盲审任务书生成与 `ui.visual_review` 硬门禁及历史存量包兼容。

## 验证命令与退出码

- `python -X utf8 -m unittest tests.test_runtime_init tests.test_runtime_check tests.test_agent_prompt_verification tests.test_plan_lifecycle` —— 退出码：0（Ran 93 tests, OK；验证层级：`focused_test`）。
- `python -X utf8 -m unittest tests.test_release_version_sync tests.test_project_install tests.test_project_upgrade tests.test_eval_cli_cases tests.test_cli_surface tests.test_agent_prompt_verification` —— 退出码：0（Ran 91 tests in 116.977s, OK, skipped=4；验证层级：`focused_test` / `package_or_install`）。
- `python -X utf8 -m unittest discover -s tests -p "test_*.py"` —— 退出码：0（Ran 571 tests in 305.808s, OK, skipped=12 为 Windows 无符号链接权限等既有条件跳过；验证层级：`repository_full_test`）。
- `npm --prefix dsh-plugin test` 与 `npm --prefix dsh-plugin run verify`、`npm pack --dry-run` —— 退出码：0（164 passed, 0 failed，`@aiwaretop/dsh-docs-harness is publishable`；验证层级：`package_or_install`）。
- `python -X utf8 scripts/harness.py release sync --target . --strict --json` —— 退出码：0（`status=consistent`, `version_truth=2.44.0`, `changelog_top_version=2.44.0`；验证层级：`package_or_install`）。
- `python -X utf8 scripts/harness.py project diff --target . --json`、`structure check --target . --json`、`assets-check --target . --strict --json`、`self-test --target . --json` —— 全部退出码：0（违规 0 条、警告 0 条；验证层级：`focused_test`）。
- 隔离临时目录 CLI 走查 + `python -X utf8 scripts/harness.py runtime check --target . --packet .docs-harness/runtime/visual-director-preset-prompt/packet.json --json` —— 退出码：0（`status=passed`；验证层级：`local_runtime`）。
- 本机 10 个下游项目 `project upgrade --apply` → `project diff` → `project check` → `assets-check --fast` —— 10/10 升级落盘成功（退出码 3 待提交）、10/10 `diff_changes=0`、10/10 `red=[]`、9/10 `assets-check --fast` 退出码 0（仅 `zbuddy-mobile` 因用户未提交的进行中半成品任务缺 `evidence/run.log` 退出码 1，存量历史包全通；验证层级：`package_or_install`）。
- `python -X utf8 scripts/harness.py report check --target . --path .docs-harness/reports/2026-12-07-visual-director-preset-prompt.md --json` —— 退出码：0（`status=passed`）。

## 未覆盖项

- 源仓 `docs-harness` 与本机 10 个已刷入 `2.44.0` 的下游工作区均尚未执行 `git commit`、`git tag v2.44.0` 与 `git push`（保留待用户确认提交推送策略，尤其是 `zbuddy-mobile`、`zbuddy-desktop`、`content-system`、`zbuddy-recording-card-sdk` 工作区含有用户未提交的业务改动）。
- 本机无本地克隆的 3 个远端维护项目（`onceright`、`awesome-llm-made-videos`、`avatanel`）尚未通过临时浅克隆推送远端升级提交；暂停维护的 `dsh`、`dsh-buddy` 按约定未升级。
- Windows 当前环境缺少 `SeCreateSymbolicLinkPrivilege` 权限，全仓单测中 12 项既有符号链接安全测试按平台条件跳过。
