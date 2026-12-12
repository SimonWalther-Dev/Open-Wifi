import unittest

from open_wifi.diagnostics import validate_host
from open_wifi.recommendations import build_recommendations


class RecommendationTests(unittest.TestCase):
    def setUp(self):
        self.network = {"connection": "Wi-Fi", "ssid": "Example", "signal_percent": 80}

    def test_low_latency_is_reported_as_good(self):
        result = build_recommendations(
            {"avg_ms": 24.0, "loss_percent": 0.0, "status": "ok"}, self.network, "en"
        )
        self.assertIn("Latency is excellent for most real-time applications.", result)

    def test_very_high_latency_is_reported(self):
        result = build_recommendations(
            {"avg_ms": 2000.0, "loss_percent": 0.0, "status": "ok"}, self.network, "en"
        )
        self.assertIn("Latency is very high and is likely to cause noticeable delays.", result)

    def test_packet_loss_is_reported(self):
        result = build_recommendations(
            {"avg_ms": 90.0, "loss_percent": 25.0, "status": "ok"}, self.network, "en"
        )
        self.assertIn(
            "Significant packet loss was measured. This can cause freezes, voice dropouts and disconnects.",
            result,
        )

    def test_german_recommendations_are_available(self):
        result = build_recommendations(
            {"avg_ms": 200.0, "loss_percent": 0.0, "status": "ok"}, self.network, "de"
        )
        self.assertTrue(any("Latenz" in item for item in result))

    def test_custom_ip_and_hostname_are_accepted(self):
        self.assertTrue(validate_host("8.8.8.8"))
        self.assertTrue(validate_host("dns.google"))

    def test_invalid_host_is_rejected(self):
        self.assertFalse(validate_host(""))
        self.assertFalse(validate_host("bad host"))
        self.assertFalse(validate_host("example.com;shutdown"))


if __name__ == "__main__":
    unittest.main()
