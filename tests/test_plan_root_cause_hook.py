"""防治标 Stop Hook 决策提案识别与防误拦回归测试。"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from plan_root_cause_hook import ANTIGRAVITY_CHALLENGE_REASON, CHALLENGE_REASON, evaluate_stop  # noqa: E402


class StopHookDecisionProposalTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _write_jsonl(self, name: str, entries: list[dict]) -> str:
        path = self.tmp_dir / name
        with path.open("w", encoding="utf-8") as handle:
            for item in entries:
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        return str(path)

    def _eval_agy(self, name: str, user_text: str, reply: str, guard_name: str) -> dict:
        tpath = self._write_jsonl(name, [
            {"type": "USER_INPUT", "content": f"<USER_REQUEST>\n{user_text}\n</USER_REQUEST>"},
            {"type": "PLANNER_RESPONSE", "tool_calls": [{"name": "read_file", "args": {"Path": '"scripts/host_rules.py"'}}]},
            {"type": "PLANNER_RESPONSE", "content": reply},
        ])
        return evaluate_stop(
            {
                "hookEventName": "Stop",
                "terminationReason": "NO_TOOL_CALL",
                "fullyIdle": True,
                "continuationActive": False,
                "transcriptPath": tpath,
                "lastUserInput": user_text,
            },
            guard_cache_path=self.tmp_dir / guard_name,
        )

    def test_casual_prompt_with_decision_proposal_reply_triggers_challenge(self) -> None:
        proposal_reply = (
            "应该更新。核对完规则源文件后，建议把两条红线写进 scripts/host_rules.py 与 scripts/agent_prompt.md，"
            "避免原型整写与并发子智能体撞锁。\n\n"
            "### 你来拍板怎么落（请选择）：\n"
            "1. （推荐）全局规则详写 + 通用入口精炼 2 句，补齐对应测试与文档。\n"
            "2. 仅更新 Antigravity 全局规则，不动项目受管区块。\n"
            "3. 只挑其中几条做。"
        )
        hit = self._eval_agy(
            "agy_casual_proposal.jsonl",
            "好，那是不是应该更新到docs harness上",
            proposal_reply,
            "guard_casual_hit.json",
        )
        self.assertEqual(hit, {"decision": "continue", "reason": ANTIGRAVITY_CHALLENGE_REASON})

    def test_readonly_numbered_analysis_and_yesno_question_do_not_trigger(self) -> None:
        readonly_reply = (
            "耗时拆分结论：总跨度 3 小时 41 分，AI 净耗时 1 小时 54 分，主要瓶颈如下：\n"
            "1. 原型 HTML 整文件生成了 3 遍，累计耗掉 15 分钟模型输出并推高上下文。\n"
            "2. 四路并发子智能体重复读取公共底座并反复运行测试，拉长了等待尾巴。\n"
            "3. 上下文逼近上限触发了 2 次自动压缩，额外耗掉 2 分半。"
        )
        self.assertEqual(
            self._eval_agy("agy_readonly.jsonl", "这个任务你拆分下耗时", readonly_reply, "guard_ro.json"),
            {},
        )
        yesno_reply = (
            "本机配置完好，刚才没拦住是因为问句太口语且正文未触发方案词。"
            "暴露出的盲区是口语提问后 AI 直接端出改动建议。要不要我顺手把这个盲区补进脚本？" * 2
        )
        self.assertEqual(
            self._eval_agy("agy_yesno.jsonl", "那在我问之前，为什么没有拦一次", yesno_reply, "guard_yn.json"),
            {},
        )

    def test_cli_completed_closeout_summary_does_not_trigger(self) -> None:
        closeout_reply = (
            "三项已全部完成并核验通过：\n\n"
            "### 结果\n"
            "1. `opc-skills` 已无冲突对齐到 `2.46.3`，3 项本地业务改动完整保留，健康检查全通过。\n"
            "2. 本机全局规则与钩子已同步到 `2.46.3`，上下文预算钩子已接入。\n"
            "3. `memware-cloud` 已克隆就绪且健康检查全通过。\n\n"
            "### 要你定\n"
            "1. `opc-skills` 本地领先 1 条提交，是否现在推送到远端（推荐等业务改动确认后一并处理）。\n\n"
            "### 局限\n"
            "- 本次未改动 `docs-harness` 源仓文件，也未自动运行各下游项目的业务单元测试。"
        )
        self.assertEqual(
            self._eval_agy(
                "agy_cli_closeout.jsonl",
                "1、按推荐\n2、按推荐\n3、把 memware-cloud 克隆到本机",
                closeout_reply,
                "guard_cli_closeout.json",
            ),
            {},
        )
        # 即使提问里包含“方案”且全程通过命令行完成（未调用文件编辑工具），标准四段式收尾仍不误拦
        closeout_no_keyword = (
            "执行结果如下：\n\n"
            "### 结果\n"
            "1. 下游仓库已对齐最新主干，保留 3 项本地业务改动。\n"
            "2. 全局规则与钩子已同步到最新版本。\n\n"
            "### 要你定\n"
            "1. 本地提交是否立即推送（推荐确认业务改动后一并推送）。\n\n"
            "### 局限\n"
            "- 未运行下游业务单测。"
        )
        self.assertEqual(
            self._eval_agy(
                "agy_cli_plan_closeout.jsonl",
                "按这个方案执行一下",
                closeout_no_keyword,
                "guard_cli_plan_closeout.json",
            ),
            {},
        )

    def test_numbered_explanation_quoting_trigger_words_does_not_trigger(self) -> None:
        explain_reply = (
            "这是一次误触发：刚才已经执行完了，但钩子把它误认成了待拍板方案。\n\n"
            "原因由两件事叠加造成：\n\n"
            "1. 钩子没认出已经执行完了：命令行完成的操作没有经过文件编辑工具，回复里也避开了固定术语。\n"
            "2. 标准收尾汇报撞上了拍板方案识别规则：该规则检查正文是否出现 `1.` `2.` 编号项、"
            "「你定 / 拍板 / 推荐」等决策词和「改动」等动作词，结果把标准收尾里的标题「要你定」和业务改动拼到了一起。\n\n"
            "如果你希望我顺手把这条误触发修掉，告诉我即可。"
        )
        self.assertEqual(
            self._eval_agy(
                "agy_explain_meta.jsonl",
                "为什么刚才会调用一次治本的钩子？刚才你应该是已经到执行方案阶段了",
                explain_reply,
                "guard_explain_meta.json",
            ),
            {},
        )

    def test_negated_action_phrase_does_not_false_trigger_decision_proposal(self) -> None:
        negated_reply = (
            "当前阶段仅做只读盘点，不做任何对外改动，也无需修改现有配置文件，具体清单如下：\n"
            "1. 已核对三端工作区状态与未提交改动清单。\n"
            "2. 已确认默认口径与管家职责边界，等你拍板后再决定是否推进后续事项。"
        )
        self.assertEqual(
            self._eval_agy("agy_negated.jsonl", "汇报一下当前状态", negated_reply, "guard_neg.json"),
            {},
        )

    def test_orca_bot_session_is_exempt_across_dialects(self) -> None:
        proposal_reply = (
            "修复方案：直接调整状态所有者层，清理重复缓存并补充回归测试。"
            "建议先按两步落地：\n1. （推荐）收口状态真源。\n2. 补齐边界用例，等你拍板。"
        )
        tpath = self._write_jsonl("orca_bot.jsonl", [
            {"type": "USER_INPUT", "content": "<USER_REQUEST>\n帮我出个修复方案\n</USER_REQUEST>"},
            {"type": "PLANNER_RESPONSE", "tool_calls": [{"name": "read_file", "args": {"Path": '"SOUL.md"'}}]},
            {"type": "PLANNER_RESPONSE", "content": proposal_reply},
        ])
        for payload, fallback in (
            (
                {
                    "hookEventName": "Stop",
                    "terminationReason": "NO_TOOL_CALL",
                    "fullyIdle": True,
                    "continuationActive": False,
                    "cwd": r"C:\Users\freed\.orca\bots\zbuddy",
                    "transcriptPath": tpath,
                    "lastUserInput": "帮我出个修复方案",
                },
                "",
            ),
            (
                {
                    "hookEventName": "Stop",
                    "terminationReason": "NO_TOOL_CALL",
                    "fullyIdle": True,
                    "continuationActive": False,
                    "transcriptPath": tpath,
                    "lastUserInput": "帮我出个修复方案",
                },
                r"C:\Users\freed\.orca\bots\zbuddy",
            ),
            (
                {
                    "hook_event_name": "Stop",
                    "session_id": "codex-bot-1",
                    "stop_hook_active": False,
                    "cwd": "/Users/dev/.orca/bots/agent-fast",
                    "last_assistant_message": proposal_reply,
                },
                "",
            ),
        ):
            self.assertEqual(
                evaluate_stop(payload, guard_cache_path=self.tmp_dir / "guard_bot.json", fallback_cwd=fallback),
                {},
            )

    def test_orca_antigravity_worker_uses_concise_challenge_without_repeat_prompt(self) -> None:
        orca_dir = self.tmp_dir / "orca" / "agy-sessions" / "abc123" / "brain" / "conv1"
        orca_dir.mkdir(parents=True)
        tpath = orca_dir / "transcript.jsonl"
        reply = "修复方案：直接修改配对状态机真源，去掉上层假状态与多余定时补偿。" + ("详情说明。" * 40)
        with tpath.open("w", encoding="utf-8") as handle:
            for item in (
                {"type": "USER_INPUT", "content": "<USER_REQUEST>\n帮我给个修复方案\n</USER_REQUEST>"},
                {"type": "PLANNER_RESPONSE", "tool_calls": [{"name": "read_file", "args": {"Path": '"lib/a.dart"'}}]},
                {"type": "PLANNER_RESPONSE", "content": reply},
            ):
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        res = evaluate_stop(
            {
                "hookEventName": "Stop",
                "terminationReason": "NO_TOOL_CALL",
                "fullyIdle": True,
                "continuationActive": False,
                "cwd": r"D:\Project\zbuddy-desktop",
                "transcriptPath": str(tpath),
                "lastUserInput": "帮我给个修复方案",
            },
            guard_cache_path=self.tmp_dir / "guard_orca_worker.json",
        )
        self.assertEqual(res, {"decision": "continue", "reason": CHALLENGE_REASON})
        self.assertNotIn("Worked for", res["reason"])

    def test_codex_rollout_transcript_triggers_on_plan_and_skips_after_patch(self) -> None:
        reply = "修复方案：直接调整底层超时取消链路，不再在上层缓存假状态。" + ("细节步骤。" * 40)
        plan_path = self._write_jsonl("codex_plan.jsonl", [
            {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "# AGENTS.md instructions\n<INSTRUCTIONS>rules</INSTRUCTIONS>"}]}},
            {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "配对页卡住 15 秒，给个修复方案"}]}},
            {"type": "response_item", "payload": {"type": "custom_tool_call", "name": "exec", "input": "await tools.mcp__agent_fast__batch_search({cwd:'src'})"}},
            {"type": "response_item", "payload": {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": reply}]}},
        ])
        hit = evaluate_stop(
            {
                "hook_event_name": "Stop",
                "session_id": "codex-rollout-1",
                "turn_id": "turn-1",
                "cwd": r"D:\Project\zbuddy-mobile",
                "transcript_path": plan_path,
                "stop_hook_active": False,
                "last_assistant_message": reply,
            },
            guard_cache_path=self.tmp_dir / "guard_codex_plan.json",
        )
        self.assertEqual(hit, {"decision": "block", "reason": CHALLENGE_REASON})

        edited_path = self._write_jsonl("codex_edited.jsonl", [
            {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "帮我修一下这个超时问题"}]}},
            {"type": "response_item", "payload": {"type": "custom_tool_call", "name": "exec", "input": "await tools.apply_patch({patch:'...'})"}},
            {"type": "response_item", "payload": {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": reply}]}},
        ])
        skip = evaluate_stop(
            {
                "hook_event_name": "Stop",
                "session_id": "codex-rollout-2",
                "turn_id": "turn-2",
                "cwd": r"D:\Project\zbuddy-mobile",
                "transcript_path": edited_path,
                "stop_hook_active": False,
                "last_assistant_message": reply,
            },
            guard_cache_path=self.tmp_dir / "guard_codex_edit.json",
        )
        self.assertEqual(skip, {})

    def test_dsh_native_plugin_steers_once_and_exempts_orca_bot(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not available")
        plugin_url = (ROOT / "scripts" / "dsh_root_cause_plugin.mjs").resolve().as_uri()
        hook_script = str((ROOT / "scripts" / "plan_root_cause_hook.py").resolve())
        js = (
            f"import {{ apply }} from {json.dumps(plugin_url)};\n"
            "let listener;\n"
            "const ctx = { on: (_ev, fn) => { listener = fn; }, effect: (fn) => fn() };\n"
            f"apply(ctx, {{ hookScript: {json.dumps(hook_script)}, timeoutMs: 8000 }});\n"
            "const steered = [];\n"
            "const baseReply = '修复方案：直接修改状态所有者层，移除上层假状态与多余补丁。' + '说明详情。'.repeat(40);\n"
            "const makeAgent = (cwd, events) => ({\n"
            "  session: { header: { id: 'sess-' + Date.now() + '-' + Math.random() + '-' + cwd, cwd }, events },\n"
            "  steer: (msg) => steered.push({ cwd, msg }),\n"
            "});\n"
            "const events = [\n"
            "  { type: 'user/message', data: { source: { kind: 'user' }, content: [{ type: 'text', text: '给个修复方案，先别改代码' }] } },\n"
            "  { type: 'tool/call', data: { name: 'read', arguments: '{\"path\":\"src/a.ts\"}' } },\n"
            "  { type: 'assistant/message', data: { message: { content: [{ type: 'text', text: baseReply }] } } },\n"
            "];\n"
            "await listener({ agent: makeAgent('D:/Project/zbuddy-OW', events), turn: 1 });\n"
            "events.push({ type: 'user/message', data: { source: { kind: 'plugin', plugin: 'docs-harness-stop-hook' }, content: [{ type: 'text', text: steered[0]?.msg?.content?.[0]?.text || '' }] } });\n"
            "await listener({ agent: makeAgent('D:/Project/zbuddy-OW', events), turn: 1 });\n"
            "await listener({ agent: makeAgent('C:/Users/freed/.orca/bots/agent-fast', events.slice(0, 3)), turn: 2 });\n"
            "console.log(JSON.stringify({ count: steered.length, plugin: steered[0]?.msg?.source?.plugin, text: steered[0]?.msg?.content?.[0]?.text || '' }));\n"
        )
        proc = subprocess.run(
            [node, "--input-type=module", "-e", js],
            cwd=str(ROOT),
            text=True,
            encoding="utf-8",
            capture_output=True,
            check=True,
        )
        result = json.loads(proc.stdout.strip())
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["plugin"], "docs-harness-stop-hook")
        self.assertIn("这是最小的治本方案吗", result["text"])


if __name__ == "__main__":
    unittest.main()
