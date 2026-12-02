"""运行态证据包骨架生成（runtime init）、mobile_ui、同尺寸分主题与 C 级局部 UI 校验测试。"""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from harness_test_base import HarnessTestBase
from test_runtime_check import RuntimeCheckTest


class RuntimeInitAndMobileUiTest(HarnessTestBase):
    write_evidence = RuntimeCheckTest.write_evidence
    write_packet = RuntimeCheckTest.write_packet
    base_packet = RuntimeCheckTest.base_packet
    state = RuntimeCheckTest.state
    data = RuntimeCheckTest.data
    ui_packet = RuntimeCheckTest.ui_packet
    ui_images = RuntimeCheckTest.ui_images
    assert_rejected = RuntimeCheckTest.assert_rejected

    def read_packet(self, relative: str) -> dict:
        return json.loads((self.project / relative).read_text(encoding="utf-8"))

    def test_runtime_init_mobile_ui_complex_mock_passes_on_first_check(self) -> None:
        created = self.run_cli(
            "runtime", "init",
            "--target", str(self.project),
            "--task", "demo-ui",
            "--surface", "mobile_ui",
            "--risk", "complex",
            "--mock",
        )
        self.assertEqual(created["status"], "created")
        self.assertEqual(created["packet_ref"], "docs/runtime-verification/demo-ui/packet.json")
        self.assertTrue((self.project / "docs/runtime-verification/demo-ui/evidence").is_dir())

        dup = self.run_cli(
            "runtime", "init",
            "--target", str(self.project),
            "--task", "demo-ui",
            "--surface", "mobile_ui",
            "--risk", "complex",
            expected=2,
        )
        self.assertEqual(dup["code"], "runtime_packet_exists")

        packet = self.read_packet(created["packet_ref"])
        self.assertEqual(packet["surface"], "mobile_ui")
        self.assertTrue(packet["environment"]["mock"])
        self.assertIn("mock_rationale", packet["environment"])
        self.assertIn("mock_limitations", packet["environment"])

        packet["environment"].update({
            "description": "Android 14 headless emulator Pixel 7, Flutter 3.24 test build",
            "start_command": "flutter test integration_test/home_flow_test.dart",
            "data_setup": "Seeded local fixture repository with 5 sample chat sessions",
            "mock_rationale": "Backend inference service is stubbed locally because this task only changes home screen UI.",
            "mock_limitations": "Mocked backend cannot verify real network jitter, TLS handshakes, or cloud rate limits.",
        })
        for idx, flow in enumerate(packet["flows"], start=1):
            flow["name"] = f"mobile-flow-{idx}"
            flow["steps"] = [f"launch home screen for flow {idx}", f"tap session item {idx} and inspect layout"]
            flow["expected"] = f"session card {idx} opens detail header cleanly"
            flow["observed"] = f"detail header rendered in 120ms for session {idx} without truncation or jank"
        for state in packet["states"]:
            name = state["name"]
            state["expected"] = f"screen renders {name} state clearly for mobile users"
            state["observed"] = f"observed {name} banner and primary action rendered properly on 411x914 viewport"
        for item in packet["data"]:
            sc = item["scenario"]
            item["input"] = f"fixture payload for {sc} mobile case"
            item["expected"] = f"list handles {sc} payload safely"
            item["observed"] = f"UI displayed {sc} payload with clean wrapping and zero overflow pixels"
        for group, checks in (
            ("visual_checks", packet["ui"]["visual_checks"]),
            ("interaction_checks", packet["ui"]["interaction_checks"]),
            ("copy_checks", packet["ui"]["copy_checks"]),
            ("accessibility_checks", packet["ui"]["accessibility_checks"]),
        ):
            for key in list(checks):
                checks[key] = f"Verified {group}.{key} on 411x914 and 320x914 mobile screenshots with concrete layout metrics"
        for idx, probe in enumerate(packet["probes"], start=1):
            probe["result"] = f"Probe {idx} triggered expected guard and recovered cleanly after retry action"
        packet["no_defect_rationale"] = "Exercised both invalid payload and recovery probes across 411x914 and 320x914 viewports with zero layout clipping or crashes."
        packet["iterations"][0]["summary"] = "Pass 1 verified all mobile flows, states, data scenarios, and both viewports cleanly."
        packet["conclusion"] = "Mobile UI flows, states, data scenarios, and dual viewports passed local runtime verification cleanly."

        self.write_packet(
            created["packet_ref"],
            packet,
            {
                "viewport-1.png": b"mobile-vp-1" + b"a" * 2048,
                "viewport-2.png": b"mobile-vp-2" + b"b" * 2048,
            },
        )
        res = self.run_cli("runtime", "check", "--target", str(self.project), "--packet", created["packet_ref"])
        self.assertEqual(res["status"], "passed", res)
        self.assertEqual(res["errors"], [])
        self.assertEqual(res["warnings"], [])

        forced = self.run_cli(
            "runtime", "init",
            "--target", str(self.project),
            "--task", "demo-ui",
            "--surface", "mobile_ui",
            "--risk", "complex",
            "--force",
        )
        self.assertEqual(forced["status"], "created")
        self.assertTrue((self.project / created["packet_ref"]).is_file())

    def test_mobile_ui_triggers_full_ui_validation(self) -> None:
        packet = self.ui_packet("mobile-full")
        packet["surface"] = "mobile_ui"
        packet["ui"]["viewports"] = [
            {"name": "default-light", "size": "411x914", "theme": "light", "evidence_refs": ["evidence/desktop.png"]},
        ]
        rel = self.write_packet("docs/runtime-verification/mobile-full/packet.json", packet, self.ui_images())
        self.assert_rejected(rel, "runtime_ui_viewports")

    def test_same_size_different_theme_viewports_rules(self) -> None:
        # 411x914 (light) + 411x914 (dark) + 320x914 (light) => passes
        packet = self.ui_packet("mobile-themes")
        packet["surface"] = "mobile_ui"
        packet["ui"]["viewports"] = [
            {"name": "default-light", "size": "411x914", "theme": "light", "evidence_refs": ["evidence/desktop.png"]},
            {"name": "default-dark", "size": "411x914", "theme": "dark", "evidence_refs": ["evidence/extra.png"]},
            {"name": "narrow-light", "size": "320x914", "theme": "light", "evidence_refs": ["evidence/mobile.png"]},
        ]
        packet["ui"]["evidence_refs"] = ["evidence/desktop.png", "evidence/extra.png", "evidence/mobile.png"]
        rel = self.write_packet("docs/runtime-verification/mobile-themes/packet.json", packet, self.ui_images())
        ok = self.run_cli("runtime", "check", "--target", str(self.project), "--packet", rel)
        self.assertEqual(ok["status"], "passed", ok)
        self.assertEqual(ok["checked"]["viewports"], 3)

        # Only 411x914 (light) + 411x914 (dark) => 1 distinct size => rejected
        single_size = copy.deepcopy(packet)
        single_size["task"] = "mobile-one-size"
        single_size["ui"]["viewports"] = packet["ui"]["viewports"][:2]
        single_size["ui"]["evidence_refs"] = ["evidence/desktop.png", "evidence/extra.png"]
        rel2 = self.write_packet("docs/runtime-verification/mobile-one-size/packet.json", single_size, self.ui_images())
        self.assert_rejected(rel2, "runtime_ui_viewport_duplicate")

        # Same size mixing unthemed + themed => rejected
        mixed = copy.deepcopy(packet)
        mixed["task"] = "mobile-mixed-theme"
        mixed["ui"]["viewports"][1] = {"name": "default-other", "size": "411x914", "evidence_refs": ["evidence/extra.png"]}
        rel3 = self.write_packet("docs/runtime-verification/mobile-mixed-theme/packet.json", mixed, self.ui_images())
        self.assert_rejected(rel3, "runtime_ui_viewport_duplicate")

        # Invalid theme enum => rejected
        bad_theme = copy.deepcopy(packet)
        bad_theme["task"] = "mobile-bad-theme"
        bad_theme["ui"]["viewports"][0]["theme"] = "sepia"
        rel4 = self.write_packet("docs/runtime-verification/mobile-bad-theme/packet.json", bad_theme, self.ui_images())
        self.assert_rejected(rel4, "runtime_ui_viewport_theme")

    def test_simple_ui_local_packet_passes_and_rejects_acceptance_ref(self) -> None:
        created = self.run_cli(
            "runtime", "init",
            "--target", str(self.project),
            "--task", "demo-minor",
            "--surface", "mobile_ui",
            "--risk", "simple",
        )
        self.assertEqual(created["packet_ref"], ".docs-harness/runtime/demo-minor/packet.json")
        packet = self.read_packet(created["packet_ref"])
        self.assertEqual(len(packet["ui"]["viewports"]), 1)
        self.assertIn("visual_checks", packet["ui"])
        self.assertIn("copy_checks", packet["ui"])
        self.assertNotIn("interaction_checks", packet["ui"])

        packet["environment"].update({
            "description": "Android 14 headless widget test harness with golden snapshot capture",
            "start_command": "flutter test test/widgets/status_row_test.dart",
            "data_setup": "Single fixture status item with normal and error badge states",
        })
        packet["flows"][0].update({
            "name": "status-row-alignment",
            "steps": ["render status row widget with updated copy and capture golden"],
            "expected": "status icon aligns vertically with badge text",
            "observed": "icon and label shared 20px vertical centerline in captured widget snapshot",
        })
        for state in packet["states"]:
            state["expected"] = f"status row renders {state['name']} copy cleanly"
            state["observed"] = f"verified {state['name']} badge text and alignment in widget snapshot"
        for item in packet["data"]:
            item["input"] = f"widget fixture for {item['scenario']}"
            item["expected"] = f"status row displays {item['scenario']} text"
            item["observed"] = f"captured widget rendered {item['scenario']} label without clipping"
        for group in ("visual_checks", "copy_checks"):
            for key in list(packet["ui"][group]):
                packet["ui"][group][key] = f"Verified minor UI tweak {group}.{key} in 411x914 widget screenshot"
        packet["probes"][0]["result"] = "Long translated badge text truncated with ellipsis and did not push trailing icon off-screen"
        packet["no_defect_rationale"] = "Checked normal, error, and long-copy states in widget screenshot; alignment and copy matched specification with zero regressions."
        packet["iterations"][0]["summary"] = "Pass 1 verified updated status row alignment and copy in headless widget test."
        packet["conclusion"] = "Minor C-level mobile UI alignment and copy adjustment passed lightweight local verification."

        self.write_packet(
            created["packet_ref"],
            packet,
            {"viewport-1.png": b"minor-widget" + b"w" * 2048},
        )
        ok = self.run_cli("runtime", "check", "--target", str(self.project), "--packet", created["packet_ref"])
        self.assertEqual(ok["status"], "passed", ok)
        self.assertEqual(ok["root_kind"], "local")
        self.assertEqual(ok["errors"], [])

        # Simple UI with acceptance_ref is rejected by both init and check
        init_rejected = self.run_cli(
            "runtime", "init",
            "--target", str(self.project),
            "--task", "demo-linked",
            "--surface", "mobile_ui",
            "--risk", "simple",
            "--acceptance-ref", "docs/acceptance/ui-acc.json",
            expected=2,
        )
        self.assertEqual(init_rejected["code"], "runtime_packet_risk_invalid")

        packet["acceptance_ref"] = "docs/acceptance/ui-acc.json"
        self.write_json(created["packet_ref"], packet)
        self.assert_rejected(created["packet_ref"], "runtime_packet_risk_invalid")

    def test_runtime_cli_rejects_mismatched_action_flags(self) -> None:
        bad_init = self.run_cli(
            "runtime", "init",
            "--target", str(self.project),
            "--task", "demo-a",
            "--surface", "cli",
            "--risk", "simple",
            "--packet", ".docs-harness/runtime/demo-a/packet.json",
            expected=2,
        )
        self.assertEqual(bad_init["code"], "unsupported_flag")

        bad_check = self.run_cli(
            "runtime", "check",
            "--target", str(self.project),
            "--packet", ".docs-harness/runtime/demo-a/packet.json",
            "--surface", "cli",
            expected=2,
        )
        self.assertEqual(bad_check["code"], "unsupported_flag")


if __name__ == "__main__":
    unittest.main()
