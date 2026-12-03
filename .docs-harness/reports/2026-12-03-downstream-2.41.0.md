# 2026-12-03 Docs Harness 2.41.0 发布推送与三项目本地升级记录

## 任务概况

- 上游发布：`docs-harness` 2.41.0 提交 `94a6103` 并打标签 `v2.41.0`，已推送至 `origin/main` 与 `origin/v2.41.0`。
- 本地升级目标：`D:\Project\zbuddy-mobile`、`D:\Project\zbuddy-desktop`、`D:\Project\antiwave`。
- 前台/后台验证说明：全程在后台进程非交互执行提交、推送、升级与只读校验，未弹出任何可见窗口或抢夺焦点，前台持续时长 0 秒。

## 改动路径

- `docs-harness`（上游）：提交 `94a6103`（25 个文件，含 `2026-12-03-release-2.41.0.md`）并推送分支与标签 `v2.41.0`。
- `D:\Project\zbuddy-mobile`：通过 `project upgrade --apply` 刷新 `AGENTS.md`、`scripts/agent_prompt.md`、`scripts/host_rules.py`、`plan-templates/profiles/frontend-ui.json`、`.docs-harness/config.json`（均未替下游提交，因工作区存在未提交业务改动）。
- `D:\Project\zbuddy-desktop`：通过 `project upgrade --apply` 刷新上述 5 个受管文件（未替下游提交，因工作区存在未提交业务改动）。
- `D:\Project\antiwave`：通过 `project upgrade --apply` 刷新上述 5 个受管文件（未替下游提交，因工作区存在未提交业务改动）。
- `.docs-harness/reports/2026-12-03-downstream-2.41.0.md`（本收尾记录，随本仓入库）。

## 验证命令与退出码

- 验证层级：`package_or_install`（L4）
- 上游发布与推送：`git commit` + `git tag v2.41.0` + `git push origin main v2.41.0` → 退出码 0（提交 `94a6103`、`v2.41.0` 已同步远端）。
- 三项目升级与漂移核对：
  - `python scripts/harness.py project upgrade --target <项目> --apply --json`（3 项均写入 5 个受管文件，无冲突、`host_hook.rules_updated=[]` 幂等）
  - `python scripts/harness.py project diff --target <项目> --json` → 退出码 0（`zbuddy-mobile`、`zbuddy-desktop`、`antiwave` 的 `changes` 均为 `0`）
  - `python scripts/harness.py project check --target <项目> --json` → 三项目均 `red=0`、`delivery_status=pending_commit`（`zbuddy-mobile` 存量 `yellow=1` 为 `TODO.md` 17 条格式提示；`zbuddy-desktop` 与 `antiwave` 为 `yellow=0`）
  - `AGENTS.md` 字节与统一输出规范核对：`zbuddy-mobile` 23,078 B（含 `## 输出规范`）、`zbuddy-desktop` 28,790 B（含 `## 输出规范`，项目自定义正文较长导致超 24 KB 提醒线）、`antiwave` 17,804 B（含 `## 输出规范`）。

## 编码质量自查

1. **是否引入了重复逻辑及依据**：没有。全部下游升级直接调用 `scripts/harness.py project upgrade --apply` / `project diff` / `project check` 标准命令完成。
2. **新增抽象各自的职责**：无代码或抽象新增，仅执行发布推送与下游升级并落盘记录。

## 未覆盖项

- 三个下游项目当前工作区均含既有进行中的业务改动，本次未在下游项目内执行 `git commit` 或业务单测/构建；`zbuddy-desktop` 的 `AGENTS.md`（28,790 B）因项目自定义部分较长超过 24 KB 截断预警线，未擅自裁剪其项目规则。
