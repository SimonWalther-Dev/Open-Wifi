import unittest

from open_wifi.advanced_diagnostics import build_smart_analysis, report_payload


class AdvancedDiagnosticsTests(unittest.TestCase):
    def test_bufferbloat_like_increase_is_flagged_cautiously(self):
        findings = build_smart_analysis(
            {"avg_ms": 20, "loss_percent": 0, "jitter_ms": 2},
            {"signal_percent": 85},
            {"idle_ms": 20, "loaded_ms": 250},
        )
        messages = [item[1] for item in findings]
        self.assertTrue(any("bufferbloat" in message.lower() for message in messages))
        self.assertTrue(any("not proof" in message.lower() for message in messages))

    def test_report_contains_privacy_note_and_measurements(self):
        report = report_payload(
            {"avg_ms": 25, "loss_percent": 0},
            {"ssid": "Example"},
        )
        self.assertEqual(report["ping"]["avg_ms"], 25)
        self.assertIn("privacy_note", report)
        self.assertEqual(report["network"]["ssid"], "Example")


if __name__ == "__main__":
    unittest.main()
