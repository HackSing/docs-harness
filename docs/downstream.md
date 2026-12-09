# 下游项目

docs-harness 发版后需要同步升级的下游项目。本文只记项目名和远端仓库，不记本地路径：各机器、各系统的克隆位置不同，升级时按本机实际位置操作。

## 维护中

| 项目 | 远端仓库 | 备注 |
|---|---|---|
| opc-skills | `HackSing/opc-skills` | Windows 上克隆会因超长文件名失败；需要模拟下游时改用 `ai_study` 或 `memware-cloud` |
| zbuddy-mobile | `HackSing/zbuddy-mobile` | 2026-10-25 以干净 worktree 升级到 2.34.0（main `06dd5b0`）；本机克隆仍在 `feat/membership`，未改动。仓库内存在 585 字符路径，Windows 完整 worktree 会失败；升级时用临时稀疏克隆排除 `docs/external/`。 |
| zbuddy-desktop | `HackSing/zbuddy-desktop` | 2026-10-25 升级到 2.34.0（main `09f75d0b`）；本机 main 落后 1 个提交，需 pull。`origin` 配了 GitHub 与 codeup 两个 pushurl，推送 `origin` 会同时推两边；推送前先 `git config --get-all remote.origin.pushurl` 确认。codeup 一律走 SSH（`git@codeup.aliyun.com:6819b146f9ff7623b1eca75a/zbuddy-desktop.git`）：HTTPS 在没有终端的会话里取不到凭据，推送会失败。pushurl 还是 HTTPS 的机器，先删 HTTPS 那条：`git remote set-url --push --delete origin 'codeup\.aliyun\.com'`，再加 SSH：`git remote set-url --push --add origin git@codeup.aliyun.com:6819b146f9ff7623b1eca75a/zbuddy-desktop.git`，最后用 `git push --dry-run origin main` 确认输出两行结果。脚本里推送可加 `GIT_SSH_COMMAND="ssh -o BatchMode=yes"`，缺钥匙时直接报错，不会卡在密码提示上 |
| ai_study | `HackSing/ai_study` | 2026-09-24 以 2.21.1 接入 main。功能分支 `feat/theorem-formula-rules` 也新增过 `CLAUDE.md`，合并 main 时会出现双方新增冲突：保留分支版本，再跑一次 `project upgrade --apply` 补回受管区块 |
| avatanel | `HackSing/avatanel` | 默认分支是 `master`，推送用 `git -C <下游目录> push origin master`。`.docs-harness/inputs/` 里有早期提交入库的一次性输入文件，2.16.1 起该目录带嵌套 `.gitignore`，会出现旧文件受跟踪、新文件被忽略的混合状态，处置待定 |
| memware-cloud | `HackSing/memware-cloud` | 2026-11-22 以 2.36.0 接入 main（`d79efbb`）。Next.js + Cloudflare 项目，CI 不跑 harness 检查，只靠本机 pre-commit。接入时补了 .gitignore 的 __pycache__/ 与 *.pyc |
| memware | `HackSing/memware` | 2026-12-09 以 2.46.3 接入 main（`5b5cbfb`），在临时 worktree 中完成并快进同步本机主克隆。Bun + TypeScript 项目，CI 不跑 harness 检查，只靠本机 pre-commit。接入时补了 .gitignore 的 __pycache__/ 与 *.pyc |
| antiwave | `HackSing/antiwave` | 2026-11-22 以 2.36.0 接入 main（`40d3358`），在临时 worktree 中完成。本机克隆目录名曾为 `aiwavetop`（当前本机已有 `d:\Project\antiwave`），接入时补了 .gitignore 的 __pycache__/ 与 *.pyc |

### 2026-12-09 批量升级（2.46.4）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| ai_study | 2.46.3 | `068ad5e` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| memware-cloud | 2.46.3 | `4621b03` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| zbuddy-desktop | 2.46.3 | `f422a93b` | 本机干净 `main` 拉新后原地升级，GitHub 与 `codeup` 均已推送且哈希一致，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 11 WARN） |
| zbuddy-mobile | 2.46.3 | `99d44442` | 本机干净 `main` 拉新后原地升级，pushed（仅 GitHub `main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 24 WARN） |
| avatanel | 2.46.3 | `ac79a2a` | 本机干净 `master` 拉新后原地升级，push `master`，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| antiwave | 2.46.3 | `0310f1e` | 基于 `origin/main` 的临时 worktree 升级并推送（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN；本机工作区亦已无冲突刷入 2.46.4 受管文件，保留未提交业务改动未动） |
| opc-skills | 2.46.3 | `fd9fca72` | 基于 `origin/main` 的临时 worktree 升级并推送（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN；本机工作区已将 1 个未推业务提交变基至 2.46.4 并保留 3 项未提交业务改动未动） |
| memware | 2.46.3 | `ceaf459` | 同日新接入后基于 `origin/main` 的临时 worktree 顺手升级并推送（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN）；本机主克隆已快进同步至 `ceaf459`，工作区进行中的业务与计划改动原样保留未动 |

八个维护中项目的远端与本机工作区均已升级至 2.46.4（`zbuddy-desktop` GitHub 与 `codeup` 均已推送 `f422a93b`），未干扰任何进行中的本地业务改动；本机用户级防治标 Stop Hook（`~/.docs-harness/hooks/plan_root_cause_hook.py`）亦已同步刷新至 2.46.4。

### 2026-12-09 批量升级（2.46.3）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| ai_study | 2.46.2 | `eeb2a4f` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| memware-cloud | 2.46.2 | `d36dd0b` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| antiwave | 2.46.2 | `1663a7a` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| zbuddy-desktop | 2.46.2 | `81e9c2fe` | 临时浅克隆升级，GitHub 与 `codeup` 均已推送且哈希一致，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 违规；本机工作区亦已无冲突刷入 2.46.3，保留未提交业务改动未动） |
| opc-skills | 2.46.2 | `40d0045` | 临时浅克隆（`core.longpaths=true`），pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN；本机工作区亦已无冲突刷入 2.46.3，保留未提交业务改动未动） |
| zbuddy-mobile | 2.46.2 | `0b0b577` | 临时稀疏浅克隆（排除 `docs/external/`），pushed（仅 GitHub `main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 24 WARN；本机工作区亦已无冲突刷入 2.46.3，保留未提交业务改动未动） |
| avatanel | 2.46.2 | `50fadf5` | 临时浅克隆，push `master`，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |

七个维护中项目的远端均已升级并推送至 2.46.3（`zbuddy-desktop` GitHub 与 `codeup` 均已推送 `81e9c2fe`），本机存在的 6 个工作区目录亦全部更新至 2.46.3 受管文件且未干扰任何进行中的本地业务改动；本机 Antigravity 全局配置（`~/.docs-harness/hooks/context_budget_hook.py`、`~/.gemini/config/hooks.json`、`docs-harness-antigravity-subagents.md`、`docs-harness-output-rules.md` 与 `agy-fast` 的 `rules/AGENTS.local.md`）亦已同步至 2.46.3。

### 2026-12-08 批量升级（2.46.2）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| ai_study | 2.46.1 | `b1fa4cc` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| memware-cloud | 2.46.1 | `fe89f70` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| antiwave | 2.46.1 | `c753e0e` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| zbuddy-desktop | 2.46.1 | `459d10a` | 临时浅克隆升级，GitHub 与 `codeup` 均已推送且哈希一致，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 9 WARN；本机工作区亦已无冲突刷入 2.46.2，保留未提交业务改动未动） |
| opc-skills | 2.46.1 | `70c6c93` | 临时浅克隆（`core.longpaths=true`），pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN；本机工作区亦已无冲突刷入 2.46.2，保留未提交业务改动未动） |
| zbuddy-mobile | 2.46.1 | `59f7b0e` | 临时稀疏浅克隆（排除 `docs/external/`），pushed（仅 GitHub `main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 18 WARN；本机工作区亦已无冲突刷入 2.46.2，保留未提交业务改动未动） |
| avatanel | 2.46.1 | `22e82c3` | 临时浅克隆，push `master`，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |

七个维护中项目的远端均已升级并推送至 2.46.2（`zbuddy-desktop` GitHub 与 `codeup` 均已推送 `459d10a`），本机存在的 6 个工作区目录亦全部更新至 2.46.2 受管文件且未干扰任何进行中的本地业务改动；本机用户级防治标 Stop Hook（`~/.docs-harness/hooks/plan_root_cause_hook.py`）亦已同步至 2.46.2。

### 2026-12-08 批量升级（2.46.1）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| ai_study | 2.46.0 | `a214b01` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| memware-cloud | 2.46.0 | `6ccc469` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| antiwave | 2.46.0 | `6480a65` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| zbuddy-desktop | 2.46.0 | `ba70edb` | 临时浅克隆升级，GitHub 与 `codeup` 均已推送且哈希一致，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 9 WARN；本机工作区亦已无冲突刷入 2.46.1，保留未提交业务改动未动） |
| opc-skills | 2.46.0 | `0bcf2f5` | 临时浅克隆（`core.longpaths=true`），pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN；本机工作区亦已无冲突刷入 2.46.1，保留未提交业务改动未动） |
| zbuddy-mobile | 2.46.0 | `47b49a0` | 临时稀疏浅克隆（排除 `docs/external/`），pushed（仅 GitHub `main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 18 WARN；本机工作区亦已无冲突刷入 2.46.1，保留未提交业务改动未动） |
| avatanel | 2.46.0 | `60c09f1` | 临时浅克隆，push `master`，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |

七个维护中项目的远端均已升级并推送至 2.46.1（`zbuddy-desktop` GitHub 与 `codeup` 均已推送 `ba70edb`），本机存在的 6 个工作区目录亦全部更新至 2.46.1 受管文件且未干扰任何进行中的本地业务改动；本机 Antigravity 全局规则（`docs-harness-antigravity-subagents.md`、`docs-harness-output-rules.md`）亦已同步至 2.46.1。

### 2026-12-08 批量升级（2.46.0）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| ai_study | 2.45.0 | `1639e1b` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| memware-cloud | 2.45.0 | `653d22b` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| antiwave | 2.45.0 | `56ecd13` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| zbuddy-desktop | 2.45.0 | `bb9ff4d5` | 本机干净 `main` 原地升级，GitHub 与 `codeup` 均已推送且哈希一致，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 9 WARN） |
| opc-skills | 2.45.0 | `3ab4bd3` | 临时浅克隆（`core.longpaths=true`），pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN；本机工作区亦已无冲突刷入 2.46.0，保留未提交业务改动未动） |
| zbuddy-mobile | 2.45.0 | `4b22b5d` | 临时稀疏浅克隆（排除 `docs/external/`），pushed（仅 GitHub `main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 19 WARN；本机工作区亦已无冲突刷入 2.46.0，保留未提交业务改动未动） |
| avatanel | 2.45.0 | `50156d1` | 临时浅克隆，push `master`，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |

七个维护中项目的远端均已升级并推送至 2.46.0（`zbuddy-desktop` GitHub 与 `codeup` 均已推送 `bb9ff4d5`），本机存在的 6 个工作区目录亦全部更新至 2.46.0 受管文件且未干扰任何进行中的本地业务改动；`dispatch`/`suiyi`/`onceright`/`awesome-llm-made-videos`/`content-system` 已按约定移出下游维护清单。

### 2026-12-08 批量升级（2.45.0）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| dispatch | 2.44.0 | `5504b21` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| suiyi | 2.44.0 | `9eb4078` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN；本机工作区亦已刷入 2.45.0，保留未提交业务改动未动） |
| memware-cloud | 2.44.0 | `9faa169` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| ai_study | 2.44.0 | `1c68ef8` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| antiwave | 2.44.0 | `a68f6d1` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN；本机工作区亦已刷入 2.45.0，保留未提交业务改动未动） |
| opc-skills | 2.44.0 | `ceb110b0` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN；本机工作区亦已刷入 2.45.0，保留本地未推提交与业务改动未动） |
| content-system | 2.44.0 | `f844200` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 2 WARN） |
| zbuddy-desktop | 2.44.0 | `108aad33` | 本机干净 `main` 拉新后原地升级，GitHub 与 `codeup` 均已推送且哈希一致，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 9 WARN） |
| zbuddy-mobile | 2.44.0 | `cab6d44f` | 本机干净 `main` 拉新后原地升级，pushed（仅 GitHub `main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 19 WARN） |
| onceright | 2.44.0 | `5291a0b` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=1`；`assets-check --fast` 1 WARN） |
| awesome-llm-made-videos | 2.44.0 | `41a87b5` | 本机干净 `main` 拉新后原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| avatanel | 2.44.0 | `a0b0f92` | 本机干净 `master` 拉新后原地升级，push `master`，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |

十二个维护中项目的远端均已升级并推送至 2.45.0（`zbuddy-desktop` GitHub 与 `codeup` 均已推送 `108aad33`），本机存在的 10 个工作区目录亦全部更新至 2.45.0 受管文件且未干扰任何进行中的本地业务改动。

### 2026-12-07 批量升级（2.44.0）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| dispatch | 2.40.0 | `75091ed` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| suiyi | 2.40.0 | `ad97b6c` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN） |
| memware-cloud | 2.40.0 | `4013199` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| ai_study | 2.40.0 | `ffc3b01` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| antiwave | 2.43.0 | `1630e4d` | 本机干净 `main` 先 `pull --ff-only` 再原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN） |
| opc-skills | 2.40.0 | `bfa7f87` | 临时 worktree（`core.longpaths=true`），pushed（`main`），`project check` passed/in_head（本机工作区亦已刷入 2.44.0，保留本地未推提交未动） |
| content-system | 2.40.0 | `79762ce` | 临时 worktree，pushed（`main`），`project check` passed/in_head（本机工作区亦已刷入 2.44.0，保留未提交业务改动未动） |
| zbuddy-desktop | 2.43.0 | `722f1825` | 临时 worktree，GitHub 与 `codeup` 均已推送且哈希一致，`project check` passed/in_head（本机工作区亦已刷入 2.44.0，保留未提交业务改动未动） |
| zbuddy-mobile | 2.43.0 | `f3a1de7` | 临时稀疏浅克隆（排除 `docs/external/`），pushed（仅 GitHub `main`），`project check` passed/in_head（本机工作区与 `zbuddy-recording-card-sdk` worktree 均已刷入 2.44.0，保留未提交业务改动未动） |
| onceright | 2.40.0 | `57ebb08` | 临时浅克隆，pushed（`main`），`project check` passed/in_head |
| awesome-llm-made-videos | 2.40.0 | `88ed2fe` | 临时浅克隆，pushed（`main`），`project check` passed/in_head |
| avatanel | 2.40.0 | `cd39ab3` | 临时浅克隆，push `master`，`project check` passed/in_head |

十二个维护中项目的远端均已升级并推送至 2.44.0（`zbuddy-desktop` GitHub 与 `codeup` 均已推送 `722f1825`），本机存在的 10 个工作区目录亦全部刷入 2.44.0 受管文件且未干扰任何进行中的本地业务改动。

### 2026-12-02 批量升级（2.40.0）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| dispatch | 2.39.1 | `ea77963a` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| suiyi | 2.39.1 | `34b1f725` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN） |
| memware-cloud | 2.39.1 | `b008dde4` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| antiwave | 2.39.1 | `ba3b3407` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN） |
| zbuddy-desktop | 2.39.1 | `0bbf1c93` | 临时 worktree，GitHub 与 `codeup` 均已推送且哈希一致，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 7 WARN） |
| ai_study | 2.39.1 | `4ee0e41a` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| content-system | 2.39.1 | `dc5239b5` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 0 WARN） |
| opc-skills | 2.39.1 | `0de52197` | 临时 worktree（`core.longpaths=true`），pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| zbuddy-mobile | 2.39.1 | `9651be63` | 临时稀疏浅克隆（排除 `docs/external/`），pushed（仅 GitHub `main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 6 WARN） |
| onceright | 2.39.1 | `030687fe` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN） |
| awesome-llm-made-videos | 2.39.1 | `6f69778b` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 0 WARN） |
| avatanel | 2.39.1 | `6bbb5930` | 临时浅克隆，push `master`，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |

十二个维护中项目的远端配置版本均读回 2.40.0（`zbuddy-desktop` GitHub 与 `codeup` 哈希均为 `0bbf1c93`）。有未提交改动的本机工作区（`antiwave`、`zbuddy-desktop`、`ai_study`、`content-system`、`opc-skills`、`zbuddy-mobile`）均未触碰。

### 2026-11-28 批量升级（2.39.1）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| dispatch | 2.39.0 | `79f67258` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN：`other`×1、`plan.stale`×1） |
| suiyi | 2.39.0 | `6208e04d` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN：`structure.codemap`×1） |
| memware-cloud | 2.39.0 | `e59246bb` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`） |
| antiwave | 2.39.0 | `45a8b88b` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| zbuddy-desktop | 2.39.0 | `6a35378c` | 临时 worktree，GitHub 与 `codeup`（HTTPS 补推）均已推送且哈希一致，`project check` passed/in_head（`red=0`） |
| ai_study | 2.39.0 | `4b11ba09` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| content-system | 2.39.0 | `259c84e1` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式） |
| opc-skills | 2.39.0 | `de740dcd` | 临时 worktree（`core.longpaths=true`），pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN：`other`×2） |
| zbuddy-mobile | 2.39.0 | `68d8a0a0` | 临时稀疏浅克隆（排除 `docs/external/`），pushed（仅 GitHub `main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 4 WARN：`structure.codemap`×3、`plan.stale`×1） |
| onceright | 2.39.0 | `47cb1107` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN：`entry.budget`×1） |
| awesome-llm-made-videos | 2.39.0 | `83efb69e` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| avatanel | 2.39.0 | `7fa9b507` | 临时浅克隆，push `master`，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN：`other`×1、`plan.stale`×1） |

十二个维护中项目的远端配置版本均读回 2.39.1（`zbuddy-desktop` GitHub 与 `codeup` 哈希均为 `6a35378c`）。有未提交改动或非 `main` 分支的本机工作区（`antiwave`、`zbuddy-desktop`、`ai_study`、`content-system`、`opc-skills`、`zbuddy-mobile`）均未触碰。

### 2026-11-28 批量升级（2.39.0）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| dispatch | 2.38.1 | `8116570d` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN：`other`×1、`plan.stale`×1） |
| suiyi | 2.38.1 | `f27ad111` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN：`structure.codemap`×1） |
| memware-cloud | 2.38.1 | `02ae6489` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`） |
| antiwave | 2.38.1 | `5177d795` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| zbuddy-desktop | 2.38.1 | `37d52954` | 临时 worktree，GitHub 与 `codeup` 均已推送（哈希一致），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 7 WARN，含 `entry.budget`×1） |
| ai_study | 2.38.1 | `d03e89d1` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| content-system | 2.38.1 | `9db5b5e9` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式） |
| opc-skills | 2.38.1 | `852716fd` | 临时 worktree（`core.longpaths=true`），pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| zbuddy-mobile | 2.38.1 | `1da91613` | 临时稀疏浅克隆（排除 `docs/external/`），pushed（仅 GitHub `main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 4 WARN：`structure.codemap`×3、`plan.stale`×1） |
| onceright | 2.38.1 | `e35dbc20` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN：`entry.budget`×1） |
| awesome-llm-made-videos | 2.38.1 | `e3af7966` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| avatanel | 2.38.1 | `39668574` | 临时浅克隆，push `master`，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN：`other`×1、`plan.stale`×1） |

十二个维护中项目的远端配置版本均读回 2.39.0（`zbuddy-desktop` GitHub 与 `codeup` 哈希均为 `37d52954`）。有未提交改动的本机工作区（`antiwave`、`zbuddy-desktop`、`ai_study`、`content-system`、`opc-skills`、`zbuddy-mobile`）均未触碰。

### 2026-11-27 批量升级（2.38.1）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| dispatch | 2.37.0 → 2.38.0 → 2.38.1 | `382e8ca0` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN：`other`×1、`plan.stale`×1） |
| suiyi | 2.37.0 → 2.38.0 → 2.38.1 | `9120826d` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN：`structure.codemap`×1） |
| memware-cloud | 2.37.0 → 2.38.0 → 2.38.1 | `91d68ef1` | 本机干净 `main` 原地升级，pushed，`project check` passed/in_head（`red=0, yellow=0`） |
| antiwave | 2.37.0 → 2.38.0 → 2.38.1 | `c10c50bd` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| zbuddy-desktop | 2.37.0 | `a21276a6` | 临时 worktree，GitHub 与 `codeup` 均已推送（哈希一致），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 7 WARN，含 `entry.budget`×1） |
| ai_study | 2.37.0 → 2.38.0 → 2.38.1 | `055a993f` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| content-system | 2.37.0 → 2.38.0 → 2.38.1 | `f3900c6d` | 临时 worktree，pushed（`main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式） |
| opc-skills | 2.37.0 | `a0c425a1` | 临时 worktree（`core.longpaths=true`），pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| zbuddy-mobile | 2.37.0 | `001554cc` | 临时稀疏浅克隆（排除 `docs/external/`），pushed（仅 GitHub `main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 3 WARN） |
| onceright | 2.37.0 | `477d428d` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN：`entry.budget`×1） |
| awesome-llm-made-videos | 2.37.0 | `e3f847ad` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| avatanel | 2.37.0 | `83d35607` | 临时浅克隆，push `master`，`project check` passed/in_head（`red=0, yellow=0`） |

十二个维护中项目的远端配置版本均读回 2.38.1（`zbuddy-desktop` GitHub 与 `codeup` 哈希均为 `a21276a6`；首次升级 `2.38.0` 在 `zbuddy-desktop` 77 个历史运行态包上发现逐文件 `git check-ignore` 超时后当场发布 `2.38.1` 修复并全量重升）。有未提交改动的本机工作区（`antiwave`、`zbuddy-desktop`、`ai_study`、`content-system`、`opc-skills`、`zbuddy-mobile`）均未触碰。

### 2026-11-26 批量升级（2.37.0）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| dispatch | 2.35.0 | `9e212c4e` | pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| suiyi | 2.35.0 | `781196f9` | pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| memware-cloud | 2.36.0 | `422c3420` | pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| antiwave | 2.36.0 | `96911efa` | pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| zbuddy-mobile | 2.36.0 | `aacb7467` | pushed（仅 GitHub `main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式；`assets-check --fast` 3 WARN） |
| zbuddy-desktop | 2.36.0 | `cd8cdd36` | 临时 worktree，GitHub 与 `codeup` 均已推送，`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 7 WARN，含 `entry.budget`×1） |
| ai_study | 2.35.0 | `b311a680` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| opc-skills | 2.35.0 | `6862851c` | 临时浅克隆（`core.longpaths=true`），pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 2 WARN） |
| content-system | 2.33.0 | `cdc92295` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=1` 既有 TODO 格式） |
| onceright | 2.35.0 | `8dffa4f9` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`；`assets-check --fast` 1 WARN：`entry.budget`×1） |
| awesome-llm-made-videos | 2.35.0 | `c493c72b` | 临时浅克隆，pushed（`main`），`project check` passed/in_head（`red=0, yellow=0`） |
| avatanel | 2.35.0 | `6123e8a7` | 临时浅克隆，push `master`，`project check` passed/in_head（`red=0, yellow=0`） |

十二个维护中项目的远端配置版本均读回 2.37.0（`zbuddy-desktop` GitHub 与 `codeup` 提交哈希一致）。有未提交改动的本机工作区（`zbuddy-desktop`、`ai_study`、`opc-skills`、`content-system`）均未触碰。

### 2026-11-04 批量升级（2.35.0）

| 项目 | 升级前 | 新提交 | 结果 |
|---|---|---|---|
| dispatch | 2.30.0 | `4b72ddd` | pushed，`project check` passed/in_head |
| suiyi | 2.30.0 | `f1bdc51` | pushed，passed/in_head |
| ai_study | 2.30.0 | `81db027` | 临时 worktree，pushed，passed/in_head |
| opc-skills | 2.30.0 | `ff6a768` | 临时 worktree，pushed，passed/in_head |
| onceright | 2.34.0 | `4ccf529` | 临时 worktree，pushed，passed/in_head |
| zbuddy-desktop | 2.34.0 | `a16eea56` | 临时 worktree，GitHub 与 codeup 均已推送，passed/in_head |
| zbuddy-mobile | 2.34.0 | `179ccb3` | 跳过 LFS smudge 的临时浅克隆，GitHub 已推送，passed/in_head，yellow=1（既有 TODO 格式） |
| avatanel | 2.33.0 | `42f01ff` | 浅克隆，push master，passed/in_head |
| awesome-llm-made-videos | 2.33.0 | `b982cd4` | 浅克隆，pushed，passed/in_head |
| content-system | 2.28.0 | — | 未升级：本机无克隆且无远端 |

九个项目的远端配置版本均读回 2.35.0。有未提交改动的本地工作区未触碰；ai_study、opc-skills、onceright、zbuddy-desktop 使用基于 `origin/main` 的临时 worktree，zbuddy-mobile 使用跳过 LFS smudge 的临时浅克隆。

## 暂停维护

以下项目自 2026-09-24 起暂停维护，发版时不升级、不检查。项目本身和其中已安装的 harness 保留，未卸载。恢复维护时移回上表。

| 项目 | 停留版本 | 说明 |
|---|---|---|
| dsh-buddy | 2.21.0 | 远端 `HackSing/dsh-buddy` |
| dsh | 2.21.0 | 非 git 仓，原地安装 |
| dsh-plugin | 2.12.3 | 本仓 `dsh-plugin/` 子目录，随 DSH Buddy 预装；`vendor/` 的引擎同步（`npm run seed-vendor` + `extract-block`）一并搁置 |

## 已移出下游清单

以下项目自 2026-12-08 起不再计入下游项目，发版时不升级、不检查（项目内既有文件保留未卸载）。

| 项目 | 移出前版本 | 远端仓库 |
|---|---|---|
| dispatch | 2.45.0 | `HackSing/dispatch` |
| suiyi | 2.45.0 | `HackSing/suiyi` |
| onceright | 2.45.0 | `HackSing/onceright` |
| awesome-llm-made-videos | 2.45.0 | `HackSing/awesome-llm-made-videos` |
| content-system | 2.45.0 | `HackSing/content-system` |

## 升级步骤

**2.30.0 起**：从低于 2.30.0 的版本升级时，`project upgrade` 预览与 `--apply` 会在输出末尾打印分隔线 **「重要提示（请读）」**，内容为 Harness Plan 与 IDE Plan 的区分及 Full 方案新字段；`AGENTS.md` 受管区块同步写入相同语义。

源仓发版并推送后，对上表每个维护中的项目执行（`<下游目录>` 换成本机克隆位置）：

1. 确认工作区干净并与远端同步：`git -C <下游目录> status -sb`；落后时先 `git -C <下游目录> pull --ff-only`。有未提交改动且与远端提交重叠时，改在基于 `origin/main` 的临时 worktree 里升级。
2. 在源仓根目录运行升级：`python3 scripts/harness.py project upgrade --target <下游目录> --apply`。受管文件已写入、等待提交时退出码为 3（`needs_delivery`），属正常状态，脚本里不要用 `set -e` 把它当失败。
3. 提交受管文件，提交信息格式：`chore(harness): 升级 Docs Harness <旧版本> → <新版本> — <一句话摘要>`。受管 pre-commit 会执行 `assets-check --fast`。
4. 复核：`python3 scripts/harness.py project check --target <下游目录>`，期望 `status: passed`、`delivery_status: in_head`。
5. 推送：`git -C <下游目录> push origin main`（默认分支不是 `main` 的项目见上表备注）。

新项目首次接入改用 `project init --target <下游目录> --apply`，不带 `--apply` 时只预览（2.21.1 及更早的 `init` 没有预览模式，不带 `--apply` 也会直接写入）。目标工作区有未提交改动时，先基于 `origin/main` 建干净的 worktree 再接入。2.23.0 起，在 Windows（`core.filemode=false`）上接入时安装器会自动把钩子以 `100755` 登记进暂存区；用更早版本接入、钩子已按 `100644` 提交的仓库，`project check` 会报 `githook_index_mode` 并给出修复命令，或直接 `upgrade --apply` 一次即可修正。

每次升级都会在下游 `AGENTS.md`/`CLAUDE.md` 上产生一次受管区块 diff；`.docs-harness/tasks/.gitignore` 等本地约定目录不入库，不需要提交。
