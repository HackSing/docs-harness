# 2026-12-06 Docs Harness 2.43.0 — Antigravity 配套插件 agy-fast 强安全审查门禁、自动安装与个人优化规则同步

## 发布对象

- 版本：`2.43.0`（前版：`2.42.0`）
- 目标：
  1. 将 Antigravity 配套加速插件 `agy-fast` 及其个人优化规则 `rules/AGENTS.local.md` 纳入 `docs-harness` 的 Antigravity 宿主安装/升级链路，换电脑跑一次即可配齐，不再遗漏；
  2. 为 `agy-fast` 的安装与升级建立 **Fail-Closed 强安全审查门禁**：安装/升级前绝不先执行远端脚本，必须先完成全量静态安全审查与差异核对，任一风险命中立即拦截（零文件变更），并强制关闭插件自带的后台静默自动更新，防止绕过安全审查静默升级。
- 前台/后台验证说明：全程在后台进程非交互执行安全单测、CLI 与升级回归、真实上游 `agy-fast` v0.3.2→v0.3.4 静态安全审查、版本同步、资产检查、自检与打包校验，未弹出任何可见窗口或抢夺焦点，前台持续时长 0 秒。

## 改动路径

- `scripts/host_plugin_audit.py`（新增受管模块）：实现 `agy-fast` 安装/升级前 Fail-Closed 静态安全审查门禁（`audit_agy_fast_candidate`、`write_security_audit_report`），零代码执行校验清单与版本号、符号链接、禁入二进制/脚本后缀（仅放行官方未安装的仓库根 `install.sh`/`install.ps1`）、`mcp_config.json` 与 `hooks.json` 严格白名单、JS 导入白名单（阻断网络/vm/三方包）、动态代码执行与长 Base64 混淆、外链域名白名单与本地纯工具脚本零 `fetch`/零外链约束、凭据与敏感密钥访问、Trojan Source 隐藏 Unicode 字符、`rules/AGENTS.md` 提示词注入，并输出升级版本/文件/行级差异与 SHA-256 清单。
- `scripts/host_plugins.py`（新增受管模块）：实现零前置执行候选包暂存（`git clone --depth 1` 禁用 hooks/fsmonitor/symlinks，缺失 git 时回退 Python 标准库严格域名与路径越界校验的 GitHub tarball 下载，彻底移除未审先跑的 `npx`/`install.mjs`）、审查通过后纯 Python 原子复制受审文件、强制锁死后台静默自动更新（`enforce_agy_fast_notify_mode`，将 `~/.gemini/cache/agy-fast/config.json` 的 `autoUpdate` 锁定为 `notify`，保留 `off`）、受管 `rules/AGENTS.local.md` 幂等同步（不覆盖用户自定义版）及新增 CLI 命令 `plugin audit` / `plugin upgrade [--apply]`。
- `scripts/host_hooks.py`：接入 `host_plugins` 预览路径、探测状态、`install_host_hook` 与 `_refresh_configured_hosts` 升级联动；保持文件 589 行（≤ 600 行）。
- `scripts/harness.py`、`scripts/cli_support.py`：`VERSION` 升至 `2.43.0`，将 `host_plugin_audit.py`、`host_plugins.py` 加入 `MANAGED_MODULE_RELATIVE_FILES`，注册 `plugin` 子命令及 `audit`/`upgrade` 参数边界。
- `VERSION`、`package.json`、`SKILL.md`、`README.md`、`AGENTS.md`、`evals/evals.json`、`plan-templates/{levels,profiles}/*.json`（8 个模板）、`.docs-harness/config.json`、`dsh-plugin/scripts/verify-package.mjs`、`docs/CODEMAP.md`、`docs/contracts.md`、`CHANGELOG.md`：同步 2.43.0 版本号、模块清单、合同与变更日志。
- `tests/harness_test_base.py`、`tests/test_host_plugin_audit.py`（新增）、`tests/test_host_plugins.py`（新增）、`tests/test_host_hooks.py`：新增全部安全阻断攻击向量、新装/升级拦截、后台自动更新锁死、个人规则保护及 `plugin audit`/`plugin upgrade` 端到端 CLI 回归测试。
- `.docs-harness/reports/2026-12-06-agy-fast-host-plugin-sync.md`（本收尾记录，随本仓入库）。

## 验证命令与退出码

- 验证层级：`focused_test`（L2）+ `module_test`（L2）+ `real_flow`（L3 真实上游 `agy-fast` v0.3.2→v0.3.4 审查）+ `package_or_install`（L4）
- 安全门禁、宿主钩子、CLI 与版本同步回归：`python -X utf8 -m unittest tests.test_host_plugin_audit tests.test_host_plugins tests.test_host_hooks tests.test_cli_surface tests.test_eval_cli_cases tests.test_release_version_sync` → 退出码 `0`
- 升级回归：`python -X utf8 -m unittest tests.test_project_upgrade` → 退出码 `0`（Ran 21 tests in 29.567s，OK，skipped=2）
- 真实上游 `agy-fast` 审查实跑：`python -X utf8 scripts/harness.py plugin audit --json` → 退出码 `0`（零代码执行暂存官方 v0.3.4，11 个运行时文件 0 风险通过，产出 v0.3.2→v0.3.4 差异报告并落盘，未改动本机 v0.3.2）
- 发布门禁：`python -X utf8 scripts/harness.py release sync --target . --strict --json`（退出码 `0`）、`python -X utf8 scripts/harness.py assets-check --target . --strict --json`（退出码 `0`，违规 0 条、警告 0 条）、`python -X utf8 scripts/harness.py self-test --target . --json`（退出码 `0`）、`python -X utf8 scripts/harness.py report check --target . --path .docs-harness/reports/2026-12-06-agy-fast-host-plugin-sync.md --json`（退出码 `0`）、`npm pack --dry-run`（退出码 `0`）、`git diff --check`（退出码 `0`）。

## 编码质量自查

1. **是否引入了重复逻辑及依据**：没有。原子写入统一复用 `scripts/managed_assets.py` 的 `atomic_write_text` / `atomic_write_json`；新装、升级与 `plugin audit` 共用 `scripts/host_plugin_audit.py` 的单一静态安全审查器 `audit_agy_fast_candidate` 与统一受审文件清单 `AGY_FAST_INSTALL_FILES`。
2. **新增抽象各自的职责**：`scripts/host_plugin_audit.py` 专责只读 Fail-Closed 静态安全审查与升级差异计算（354 行，每函数 ≤ 45 行）；`scripts/host_plugins.py` 专责零前置执行暂存、原子安装、后台自动更新锁死、个人规则同步与 `plugin` CLI 入口（521 行，每函数 ≤ 55 行）；`scripts/host_hooks.py` 保持 589 行（≤ 600 行）。

## 未覆盖项

- 静态安全审查不能替代人工逐行审计业务逻辑漏洞；大版本大面积改代码时仍建议先看 `plugin audit` 差异报告再 `--apply`。
- 尚未在 macOS / Linux 真机实跑远程拉取链路（Windows 实跑与跨平台单测均已通过），未重跑其余无关模块的全仓测试，本机 `agy-fast` 仍保持 `0.3.2`。
