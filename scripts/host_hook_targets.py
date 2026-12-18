"""Codex 信任哈希同步与 DeepSeek Harness 原生 Stop 插件配置辅助。"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
from pathlib import Path
from typing import Any

from managed_assets import atomic_write_text

DSH_PLUGIN_ENTRY_ID = "docs-harness-stop-hook"
DSH_PLUGIN_SOURCE_NAME = "dsh_root_cause_plugin.mjs"
DSH_PLUGIN_REL_NAME = "./docs-harness/stop-hook-plugin.mjs"
DSH_PLUGIN_TIMEOUT_MS = 10_000


def dsh_plugin_script_path(home: Path) -> Path:
    return home / ".dsh" / "docs-harness" / "stop-hook-plugin.mjs"


def codex_command_hook_hash(
    event_label: str,
    command: str,
    *,
    timeout: int = 10,
    status_message: str | None = None,
    matcher: str | None = None,
) -> str:
    """按 Codex `version_for_toml` 规范计算命令钩子信任哈希（sha256:...）。"""
    hook_obj: dict[str, Any] = {
        "async": False,
        "command": command,
        "timeout": int(timeout),
        "type": "command",
    }
    if status_message is not None:
        hook_obj["statusMessage"] = status_message
    identity: dict[str, Any] = {"event_name": event_label, "hooks": [hook_obj]}
    if matcher is not None:
        identity["matcher"] = matcher
    serialized = json.dumps(
        identity, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(serialized).hexdigest()


def _codex_state_keys(
    hooks_path: Path, event_label: str, group_index: int, handler_index: int, *, is_windows: bool,
) -> list[str]:
    suffix = f":{event_label}:{group_index}:{handler_index}"
    if not is_windows:
        return [hooks_path.as_posix() + suffix]
    posix_path = hooks_path.as_posix()
    win_path = str(hooks_path).replace("/", "\\")
    keys = [win_path + suffix]
    if posix_path != win_path:
        keys.append(posix_path + suffix)
    return keys


def _upsert_toml_hook_state(content: str, key: str, trusted_hash: str) -> tuple[str, bool]:
    header = f"[hooks.state.'{key}']"
    block = f"{header}\nenabled = true\ntrusted_hash = \"{trusted_hash}\"\n"
    pattern = re.compile(
        rf"(?ms)^{re.escape(header)}\r?\n(?:(?!^\[).*(?:\r?\n|$))*",
    )
    match = pattern.search(content)
    if match:
        existing = match.group(0)
        if f'trusted_hash = "{trusted_hash}"' in existing and re.search(r"(?m)^\s*enabled\s*=\s*true\b", existing):
            return (content, False)
        newline = "\r\n" if "\r\n" in content else "\n"
        updated_block = block.replace("\n", newline)
        if not existing.endswith(("\n", "\r\n")):
            updated_block = updated_block.rstrip("\r\n")
        return (content[: match.start()] + updated_block + content[match.end() :], True)

    newline = "\r\n" if "\r\n" in content else "\n"
    sep = "" if (not content or content.endswith(("\n\n", "\r\n\r\n"))) else (newline if content.endswith(("\n", "\r\n")) else newline * 2)
    return (content + sep + block.replace("\n", newline), True)


def sync_codex_hook_trust(
    home: Path,
    hooks_path: Path,
    event_label: str,
    group_index: int,
    handler_index: int,
    command: str,
    *,
    timeout: int = 10,
    is_windows: bool | None = None,
) -> tuple[str, bool]:
    """将 Codex 钩子信任哈希幂等写入 `~/.codex/config.toml` 的 `[hooks.state.*]`。"""
    win = (os.name == "nt") if is_windows is None else is_windows
    config_path = home / ".codex" / "config.toml"
    existing = config_path.read_text(encoding="utf-8") if config_path.is_file() else ""
    digest = codex_command_hook_hash(event_label, command, timeout=timeout)
    updated = existing
    changed = False
    for key in _codex_state_keys(hooks_path, event_label, group_index, handler_index, is_windows=win):
        updated, did = _upsert_toml_hook_state(updated, key, digest)
        changed = changed or did
    if changed:
        atomic_write_text(config_path, updated)
    return (str(config_path), changed)


def ensure_dsh_plugin_script(source_root: Path, home: Path) -> tuple[Path, bool]:
    """幂等复制 DSH 原生 Stop Hook 插件到 `~/.dsh/docs-harness/stop-hook-plugin.mjs`。"""
    source = source_root / "scripts" / DSH_PLUGIN_SOURCE_NAME
    if not source.is_file():
        raise FileNotFoundError(f"来源包缺少 DSH 插件脚本：{source}")
    dest = dsh_plugin_script_path(home)
    data = source.read_bytes()
    if dest.is_file() and dest.read_bytes() == data:
        return (dest, False)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    return (dest, True)


def _dsh_insert_row(hook_script: Path, timeout_ms: int = DSH_PLUGIN_TIMEOUT_MS) -> dict[str, Any]:
    return {
        "insert": [{
            "id": DSH_PLUGIN_ENTRY_ID,
            "name": DSH_PLUGIN_REL_NAME,
            "config": {"hookScript": hook_script.as_posix(), "timeoutMs": int(timeout_ms)},
        }],
    }


def _extract_non_comment_body(text: str) -> str:
    return re.sub(r"(?m)^\s*#.*$", "", text).strip()


def patch_dsh_cordis_file(
    patch_path: Path,
    hook_script: Path,
    *,
    timeout_ms: int = DSH_PLUGIN_TIMEOUT_MS,
) -> bool:
    """按 DSH `insert` 补丁数组规范安全注册原生 Stop 插件（兼容 JSON-flow 与块级 YAML）。"""
    existing = patch_path.read_text(encoding="utf-8") if patch_path.is_file() else ""
    if DSH_PLUGIN_ENTRY_ID in existing and DSH_PLUGIN_REL_NAME in existing:
        return False

    row = _dsh_insert_row(hook_script, timeout_ms)
    body = _extract_non_comment_body(existing)
    if not body or body == "[]":
        header = "# 用户层 loader patch 覆盖（顶层必须是 YAML 数组；空数组表示无覆盖）\n"
        atomic_write_text(patch_path, header + json.dumps([row], ensure_ascii=False, separators=(",", ":")) + "\n")
        return True

    if body.startswith("[") and body.endswith("]"):
        close_idx = existing.rfind("]")
        prefix = existing[:close_idx].rstrip()
        suffix = existing[close_idx:]
        row_json = json.dumps(row, ensure_ascii=False, separators=(",", ":"))
        sep = "" if prefix.endswith("[") else ","
        atomic_write_text(patch_path, f"{prefix}{sep}{row_json}{suffix}")
        return True

    sep = "" if existing.endswith("\n") else "\n"
    block = (
        "- insert:\n"
        f"    - id: {DSH_PLUGIN_ENTRY_ID}\n"
        f"      name: '{DSH_PLUGIN_REL_NAME}'\n"
        "      config:\n"
        f"        hookScript: '{hook_script.as_posix()}'\n"
        f"        timeoutMs: {int(timeout_ms)}\n"
    )
    atomic_write_text(patch_path, existing + sep + block)
    return True


def is_dsh_native_configured(home: Path) -> bool:
    patch_path = home / ".dsh" / "cordis.patch.yml"
    if not patch_path.is_file() or not dsh_plugin_script_path(home).is_file():
        return False
    text = patch_path.read_text(encoding="utf-8", errors="replace")
    return DSH_PLUGIN_ENTRY_ID in text and DSH_PLUGIN_REL_NAME in text
