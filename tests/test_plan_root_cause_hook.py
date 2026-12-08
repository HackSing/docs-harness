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


if __name__ == "__main__":
    unittest.main()
