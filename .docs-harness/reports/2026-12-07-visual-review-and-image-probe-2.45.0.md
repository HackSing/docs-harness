# 2026-12-07 收尾记录：Docs Harness 2.45.0 视觉审查提速、本地图片体检与生图提示词铁律

## 改动路径

- `scripts/image_probe.py`（新增：零外部 API 依赖的 0.3 秒本地确定性图片体检模块，含标准库 PNG/JPEG/GIF/WebP 文件头宽高解析、视口尺寸匹配、可选 Pillow 白/黑废图/边缘漏底/四边安全出血探测与跨图去重）
- `scripts/visual_review.py`（升级：新增视觉素材专属 6 维尺子复用原 6 键零 schema 破坏、默认轻量档 `Model="flash"` 委派规范、纯看图禁写像素脚本铁律、严格 P0/P1/P2 分界、内置 `runtime inspect` 体检摘要块与二审复用原会话增量复核）
- `scripts/design_style_brief.py`（升级：区分交互界面与视觉素材双赛道，新增 `VISUAL_ASSET_STYLES`、`is_visual_asset_style` 与 6 条 AI 生图提示词防翻车铁律 `AI_IMAGE_PROMPT_RULES`，含禁止在生图提示词中写入具体角度/尺寸/比例数字以防画面长出标注字）
- `scripts/runtime_init.py`（升级：`cover_editorial` 与 `illustration_asset` 默认切换高清+400px 缩略/暗底双图预设，并衔接 `runtime inspect` 下一步指令）
- `scripts/runtime_check.py`（升级：复接 `image_probe.validate_packet_ui_images`，对真实图片头截图硬拒白/黑废图与尺寸方向错配，对边缘漏底与紧出血报 WARN）
- `scripts/harness.py`、`scripts/cli_support.py`、`scripts/runtime_packet.py`（接线 `runtime inspect` 子命令、参数白名单、`--help` 示例、`MANAGED_MODULE_RELATIVE_FILES` 与 `VERSION=2.45.0`）
- `scripts/host_rules.py`（升级：`docs-harness-antigravity-subagents.md` 新增视觉审查默认轻量档、禁写像素脚本、前置体检、复用会话增量复核与 AI 生图画芯/排版解耦及禁写具体角度/尺寸数字全局铁律；已同步刷新至本机 `~/.gemini/config/rules/docs-harness-antigravity-subagents.md`）
- `.docs-harness/config.json`（自托管同步至 `2.45.0` 模板与模块指纹）
- `scripts/agent_prompt.md`、`AGENTS.md`、`plan-templates/profiles/frontend-ui.json` 与其余 `plan-templates/**/*.json`（同步受管入口（CRLF 17,995 B ≤ 18,000 B）与 2.45.0 版本号）
- `VERSION`、`package.json`、`evals/evals.json`、`README.md`、`SKILL.md`、`CHANGELOG.md`、`docs/CODEMAP.md`、`docs/contracts.md`、`docs/runtime-verification/README.md`、`dsh-plugin/scripts/verify-package.mjs`（同步发版真源、打包清单、文档合同与插件打包守卫）
- `tests/test_image_probe.py`（新增）、`tests/harness_test_base.py`、`tests/test_runtime_init.py`、`tests/test_host_hooks.py`、`tests/test_agent_prompt_verification.py`（补充与扩展自动化测试）

## 验证命令与退出码

- `python3 -m unittest tests/test_image_probe.py tests/test_runtime_init.py tests/test_runtime_check.py tests/test_host_hooks.py` -> 退出码 `0`（105 tests OK）
- `python3 -m unittest tests/test_agent_prompt_verification.py tests/test_plan_lifecycle.py` -> 退出码 `0`（35 tests OK）
- 仓库 44 个测试模块分 4 组全量回归（600 tests）：
  - shard 1（112 tests）-> 退出码 `0`
  - shard 2（124 tests）-> 退出码 `0`
  - shard 4（191 tests, skipped=2）-> 退出码 `0`
  - shard 3（173 tests）首轮仅 `test_release_version_sync.py` 因 `README.md` 徽章仍为 2.44.0 失败；修复后复跑 `python3 -m unittest tests/test_release_version_sync.py` -> 退出码 `0`（1 test OK）
- 真实图片实测：`python3 scripts/harness.py runtime inspect --target /Users/aiware/projects/antiwave --image ...archival-etching-v2-raw.png --image ...cover-v2-archival.png --image ...cover-v2-archival-thumb400.png --expected-size 2752x1536 --expected-size 1600x640 --expected-size 400x160 --check-bleed --json` -> 退出码 `0`（总耗时 340ms；精准抓出原图 `bottom=2.7%, right=1.8%` 紧出血告警，成品图四边出血与之前 5 分 18 秒像素排查误差 ≤0.1%）
- `python3 scripts/harness.py release sync --target . --strict --json` -> 退出码 `0`
- `python3 scripts/harness.py assets-check --target . --strict --json` -> 退出码 `0`（违规 0 条、警告 0 条）
- `python3 scripts/harness.py structure check --target . --json` -> 退出码 `0`（0 failures, 0 warnings）
- `python3 scripts/harness.py self-test --target . --json` -> 退出码 `0`
- `npm pack --dry-run` -> 退出码 `0`（104 files，确认包含 `scripts/image_probe.py`）
- `cd dsh-plugin && npm run extract-block && npm run verify` -> 退出码 `0`（`@aiwaretop/dsh-docs-harness is publishable`）

## 验证层级

- `focused_test`（`test_image_probe.py`、`test_runtime_init.py`、`test_runtime_check.py`、`test_host_hooks.py`、`test_agent_prompt_verification.py`、`test_plan_lifecycle.py`、`test_release_version_sync.py`）
- `repository_full_test`（44 个 Python 测试模块 600 用例 + `assets-check --strict` + `structure check` + `self-test` + `release sync --strict`）
- `package_or_install`（`npm pack --dry-run`、`dsh-plugin` `extract-block` & `verify-package`、本机 Antigravity 全局规则幂等同步）
- `local_runtime`（对 `antiwave` 真实 2K/4K 封面与缩略图运行 `runtime inspect` 实测 340ms）

## 未覆盖项

- `dsh-plugin` 下的 Node 单元测试（`cd dsh-plugin && npm test`）因本机未安装 `dsh-plugin/node_modules`（缺少 devDependency `esbuild`）无法运行；本次未改动任何 `dsh-plugin/src/` 业务代码，仅更新了打包守卫文件列表并验证 `extract-block` 与 `verify-package` 全通。
- 下游业务项目批量同步升级将在本次 2.45.0 发布推送后单独执行并另记收尾报告；本次不含 npm registry 公开发布。

## 编码质量与复用自查

- **是否引入重复逻辑**：否。图片体检逻辑唯一收口在 `scripts/image_probe.py`，同时服务 `runtime inspect` 与 `runtime check`；视觉素材 6 维审查尺子复用原有 6 键 schema，零重复校验逻辑。
- **新增抽象职责**：仅新增 1 个单一职责模块 `scripts/image_probe.py`（图像文件头解析与可选 Pillow 确定性像素探针），解决送审前独立预检与 `runtime check` 终验共用的确定性像素检查需求，同时使 `scripts/runtime_check.py` 保持在 598 行（≤600 行）。

## 独立代码评审闭环与新流程实测（追加记录）

- **独立代码评审子智能体（`b19a911f-8dda-47b9-acee-86c0976fcef5`）**：经 2 轮盲审挖出并全部收口 4 个 P0（RGBA 透明图 Alpha 处理、JPEG >64KB 流式跳段解析、WebP 0x0 除零/25B `VP8L`、全页长图/单视口多图/存量未改动包目录兼容与损坏图正文/解压炸弹捕获）与 8 个 P1/P2（众数桶主色、原生未缩放 1..6px 漏边检测、`visual_review` 自动拼 `--expected-size`、受管块 CRLF 余量扩至 339 B、路径越界与非法 `--expected-size` 校验、`im.tobytes()` 替代废弃 `getdata()`、3 角共识抗噪出血、封面固定比例与证据包目录判脏），第 3 次复核获正式 **`APPROVE`**。
- **复修后回归验证**：`python3 -m unittest tests/test_image_probe.py tests/test_runtime_init.py tests/test_runtime_check.py tests/test_host_hooks.py tests/test_agent_prompt_format.py tests/test_agent_prompt_verification.py tests/test_release_version_sync.py` -> 退出码 `0`（127 tests OK）；`assets-check --strict` / `structure check` / `release sync --strict` 全部退出码 `0`（0 违规、0 告警）。
- **2.45.0 新流程隔离端到端实测（`assume-entropy-cover-v3`）**：4:3 独立画芯生图零爆框、标准合成渲染 2.4–2.5s、`runtime inspect --check-bleed` 0.23–0.25s、轻量档视觉总监（`e906e3c8-0129-4e8d-95a9-80a9059076ae`）0 次脚本调用，首轮 31s 盲审检出 `18°` P0 与左右出血 `<8%` P1、二审 15s 复用增量复核 `approved`（两轮审查合计 46s vs 旧流程 378s，提速 8.2 倍，总输入 token -76%、输出 token -77%）。

