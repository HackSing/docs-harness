# 2026-12-03 Docs Harness 2.42.0 三项目同步升级与 zbuddy-mobile 入口结构统一记录

## 任务概况

- 上游发布：`docs-harness` 2.42.0 提交 `edd6938` 并打标签 `v2.42.0`，已推送至 `origin/main` 与 `origin/v2.42.0`。
- 下游同步：`zbuddy-mobile`、`zbuddy-desktop`、`antiwave` 全部升级至 2.42.0；同步完成 `zbuddy-mobile` 入口结构「上专下通」改造、外置 `docs/agent-runbook.md` 并登记 `ADR-0068`。
- 前台/后台验证说明：全程在后台进程非交互执行提交、推送、升级、ADR 创建与只读校验，未弹出任何可见窗口或抢夺焦点，前台持续时长 0 秒。

## 改动路径

- `docs-harness`（上游）：提交 `edd6938` 并推送 `main` 与 `v2.42.0`。
- `D:\Project\zbuddy-mobile`：升级至 2.42.0；新增 `docs/agent-runbook.md`、`docs/adr/ADR-0068.json`、`docs/adr/ADR-0068.md`（由 `adr create` 生成）；更新 `docs/INDEX.md`、`docs/adr/INDEX.md`（自动同步）与 `AGENTS.md`（顶部项目红线 2,057 B + 底部受管规范 17,790 B = 19,847 B，较原先 23,078 B 降 3.2 KB）。
- `D:\Project\zbuddy-desktop`：升级至 2.42.0（`AGENTS.md` 20,719 B = 顶部项目红线 2,929 B + 底部受管规范 17,790 B）。
- `D:\Project\antiwave`：升级至 2.42.0（`AGENTS.md` 17,804 B = 标题 14 B + 受管规范 17,790 B）。
- `.docs-harness/reports/2026-12-03-downstream-2.42.0.md`（本收尾记录，随本仓入库）。

## 验证命令与退出码

- 验证层级：`package_or_install`（L4）
- 上游提交推送：`git commit` + `git tag v2.42.0` + `git push origin main v2.42.0` → 退出码 0（`edd6938`）。
- 三项目 2.42.0 升级、漂移与预算分账校验（退出码 0）：
  - `zbuddy-mobile`：`total=19,847 B`（受管 `17,790 B` + 自定义 `2,057 B`）、`status=ok`、余量 `4,153 B`、`project diff` 变更 `0`、`project check` 无预算告警（仅存量 `project_todo_format`）、`adr check` 49 项通过（0 违规 0 警告）、`assets-check --fast` 通过（0 违规、0 `entry.budget` 警告）。
  - `zbuddy-desktop`：`total=20,719 B`（受管 `17,790 B` + 自定义 `2,929 B`）、`status=ok`、余量 `3,281 B`、`project diff` 变更 `0`、`project check` `findings=[]`。
  - `antiwave`：`total=17,804 B`（受管 `17,790 B` + 自定义 `14 B`）、`status=ok`、余量 `6,196 B`、`project diff` 变更 `0`、`project check` `findings=[]`。

## 编码质量自查

1. **是否引入了重复逻辑及依据**：没有。三项目均通过统一 `project upgrade --apply` 同步同一份受管规范，`zbuddy-mobile` 的长路由与检索排除清单外置到 `docs/agent-runbook.md` 消除老版本重复条款。
2. **新增抽象各自的职责**：无代码新增；`zbuddy-mobile` 新增 `docs/agent-runbook.md` 与 `ADR-0068` 固化「上专下通」入口结构决策。

## 未覆盖项

- 三个下游项目当前均有用户进行中的业务改动，未替下游执行 `git commit` 或运行各自业务单测/构建；其他未提及的下游项目尚未同步至 2.42.0。
