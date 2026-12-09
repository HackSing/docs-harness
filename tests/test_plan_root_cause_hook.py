"""防治标 Stop Hook 决策提案识别与防误拦回归测试。"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from plan_root_cause_hook import ANTIGRAVITY_CHALLENGE_REASON, evaluate_stop  # noqa: E402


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


if __name__ == "__main__":
    unittest.main()
