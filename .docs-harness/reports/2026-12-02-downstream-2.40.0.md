# 2026-12-02 十二个下游项目升级到 2.40.0

- 前台/后台验证说明：全程在后台进程非交互执行（统一设置 `GIT_TERMINAL_PROMPT=0`、`GCM_INTERACTIVE=never`、`GIT_LFS_SKIP_SMUDGE=1`、`GIT_SSH_COMMAND="ssh -o BatchMode=yes"`，升级传 `--host skip`），未弹出任何可见窗口、弹窗或抢夺焦点，前台持续时长 0 秒。
- 发布版本：`v2.40.0`（`11528aa`，含前置提交 `0c677ed`：新增 `scripts/runtime_init.py` 提供 `runtime init` 骨架生成、`mobile_ui` 运行面、同尺寸分主题视口 `theme`、C 级局部 UI 轻量校验与 `report check` 退出码正则兼容）。

## 改动路径

- 源仓记录与索引：`docs/downstream.md`、`.docs-harness/reports/2026-12-02-downstream-2.40.0.md`。
- 12 个维护中下游仓库（各自仅暂存 `project upgrade` 返回的 `required_commit_paths`，并将 `scripts/githooks/{pre-commit,setup.sh}` 登记为 `100755`）：
  - 本机干净克隆原地升级（3 项）：`dispatch`、`suiyi`、`memware-cloud`。
  - 本机有未提交改动的工作区改用临时隔离区升级远端（6 项，本机工作区未触碰）：`antiwave`、`zbuddy-desktop`、`ai_study`、`content-system`、`opc-skills`（临时 worktree）；`zbuddy-mobile`（排除 `docs/external/` 的临时稀疏浅克隆）。
  - 无本机克隆走临时浅克隆升级远端（3 项）：`onceright`、`awesome-llm-made-videos`、`avatanel`（`master`）。

## 升级结果

| 项目 | 升级前 | 新远端提交 | `project check` | `assets-check --fast` | 方式与备注 |
|---|---|---|---|---|---|
| `dispatch` | 2.39.1 | `ea77963a` | `passed`/`in_head`（`red=0, yellow=0`） | `passed`（2 WARN） | 本机干净 `main` 原地升级 |
| `suiyi` | 2.39.1 | `34b1f725` | `passed`/`in_head`（`red=0, yellow=0`） | `passed`（1 WARN） | 本机干净 `main` 原地升级 |
| `memware-cloud` | 2.39.1 | `b008dde4` | `passed`/`in_head`（`red=0, yellow=0`） | `passed`（0 WARN） | 本机干净 `main` 原地升级 |
| `antiwave` | 2.39.1 | `ba3b3407` | `passed`/`in_head`（`red=0, yellow=0`） | `passed`（1 WARN） | 临时 worktree（已清理）；原工作区未触碰 |
| `zbuddy-desktop` | 2.39.1 | `0bbf1c93` | `passed`/`in_head`（`red=0, yellow=0`） | `passed`（7 WARN） | 临时 worktree（已清理）；GitHub 与 `codeup` 双推且哈希一致 |
| `ai_study` | 2.39.1 | `4ee0e41a` | `passed`/`in_head`（`red=0, yellow=0`） | `passed`（0 WARN） | 临时 worktree（已清理）；原工作区未触碰 |
| `content-system` | 2.39.1 | `dc5239b5` | `passed`/`in_head`（`red=0, yellow=1`） | `passed`（0 WARN） | 临时 worktree（已清理）；`yellow` 为既有 TODO 格式 |
| `opc-skills` | 2.39.1 | `0de52197` | `passed`/`in_head`（`red=0, yellow=0`） | `passed`（2 WARN） | `-c core.longpaths=true` 临时 worktree（已清理）；原工作区未触碰 |
| `zbuddy-mobile` | 2.39.1 | `9651be63` | `passed`/`in_head`（`red=0, yellow=1`） | `passed`（6 WARN） | 临时稀疏浅克隆（排除 `docs/external/`，已清理）；仅推 GitHub `origin`，`yellow` 为既有 TODO 格式 |
| `onceright` | 2.39.1 | `030687fe` | `passed`/`in_head`（`red=0, yellow=0`） | `passed`（1 WARN） | 临时浅克隆（已清理） |
| `awesome-llm-made-videos` | 2.39.1 | `6f69778b` | `passed`/`in_head`（`red=0, yellow=0`） | `passed`（0 WARN） | 临时浅克隆（已清理） |
| `avatanel` | 2.39.1 | `6bbb5930` | `passed`/`in_head`（`red=0, yellow=0`） | `passed`（2 WARN） | 临时浅克隆（已清理），推送 `master` |

## 验证命令与退出码

- `python -X utf8 d:\Project\docs-harness\scripts\harness.py project upgrade --target <dir> --apply --host skip --json`：12 个项目全部完成升级写入（退出码 3 `needs_delivery` 或原地提交后复核退出码 0）；验证层级：`package_or_install`。
- `python -X utf8 d:\Project\docs-harness\scripts\harness.py assets-check --target <dir> --fast --json`：12 次均返回 `status="passed"`、failures=0（退出码 0）；验证层级：`package_or_install`。
- 提交后 `python -X utf8 d:\Project\docs-harness\scripts\harness.py project check --target <dir> --json`：12 次均 `status="passed"`、`delivery_status="in_head"`、`red=0`（退出码 0）；验证层级：`package_or_install`。
- 推送后读回 `origin/<branch>:.docs-harness/config.json` 与 `git ls-remote`：12 个项目远端配置版本均为 `2.40.0` 且远端分支哈希与新提交一致（`zbuddy-desktop` GitHub 与 `codeup` 均为 `0bbf1c93878b9bc4680dc592288ac93f28acd8c2`）；验证层级：`package_or_install`。
- 源仓收尾自检：`report check`、`assets-check --strict --json` 与 `git diff --check` 均退出码 0；验证层级：`focused_test`。

## 编码质量自查

1. **是否引入了重复逻辑及依据**：没有。12 个下游同步全部复用源仓 `scripts/harness.py` 的 `project upgrade`/`assets-check`/`project check` 既有 CLI 接口；未修改任何下游业务代码。
2. **新增抽象各自的职责**：无新增产品代码抽象（一次性批量编排脚本置于会话 scratch 目录，未入库）。

## 未覆盖项

- `antiwave`、`zbuddy-desktop`、`ai_study`、`content-system`、`opc-skills`、`zbuddy-mobile` 六个本机有未提交改动的工作区未触碰，需在各自处理完本地改动后拉取远端 `2.40.0` 提交。
- `zbuddy-mobile` 的 `codeup` 远端未同步推送，本次仅更新了 GitHub `origin/main`。
- 暂停维护的 `dsh-buddy`（2.21.0）、`dsh`（2.21.0）、`dsh-plugin`（2.12.3）按约定未升级。
- 未运行任何下游项目的业务测试与构建；仅验证 Docs Harness 安装、`assets-check --fast`、`project check` 与远端版本读回。

## 追加记录：本机 5 个有未提交改动工作区的本地提交、合并与 2.40.0 对齐（2026-12-02）

按用户要求将原本未触碰的 5 个本机工作区全部先提交/合并本地改动，并统一对齐至 `2.40.0` 与远端 `origin/main`（`opc-skills` 本机已提前合并 `6218b42`，9 个本机克隆现全部 `ver=2.40.0`、`dirty=0`、`ahead=0/behind=0`）：

| 本机工作区 | 操作路径 | 最终 HEAD | `project check` |
|---|---|---|---|
| `zbuddy-mobile` | `merge --ff-only origin/main` → 提交 106 项本地改动 → 推送 `origin/main` | `be3d5b96` | `passed`/`in_head`（`red=0, yellow=1`） |
| `antiwave` | `merge --ff-only origin/main` → 提交 113 项本地改动 → 推送 `origin/main` | `99ae918` | `passed`/`in_head`（`red=0, yellow=0`） |
| `zbuddy-desktop` | `merge --ff-only origin/main` → 提交 4 项本地改动 → 双推 GitHub 与 `codeup`（哈希一致） | `79f69e8c` | `passed`/`in_head`（`red=0, yellow=0`） |
| `ai_study` | 提交 23 项本地改动（`79dd50a`）→ `fetch --unshallow` 恢复共同祖先 `76f44e74` → 合并 `origin/main` + `project upgrade --apply --host skip` → 推送 `origin/main` | `24c98f3` | `passed`/`in_head`（`red=0, yellow=0`） |
| `content-system` | 提交 461 项本地改动（`867617b`）→ `fetch --unshallow` 恢复共同祖先 `df8c4fa9` → 无损合并根 `AGENTS.md` 与 `Content/viral-library/AGENTS.md`（保留本地新版并保留远端 `d2c03d3` 母稿体例条目）+ `project upgrade --apply --host skip` → 推送 `origin/main` | `d2884ca` | `passed`/`in_head`（`red=0, yellow=1`） |
