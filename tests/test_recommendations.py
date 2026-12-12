import unittest

from open_wifi.recommendations import build_recommendations


class RecommendationTests(unittest.TestCase):
    def setUp(self):
        self.network = {"connection": "Wi-Fi", "ssid": "Example", "signal_percent": 80}

    def test_low_latency_is_reported_as_good(self):
        result = build_recommendations(
            {"avg_ms": 24.0, "loss_percent": 0.0}, self.network, "en"
        )
        self.assertIn("Your measured latency is low.", result)

    def test_very_high_latency_is_reported(self):
        result = build_recommendations(
            {"avg_ms": 2000.0, "loss_percent": 0.0}, self.network, "en"
        )
        self.assertIn("Your latency is very high.", result)

    def test_packet_loss_is_reported(self):
        result = build_recommendations(
            {"avg_ms": 90.0, "loss_percent": 25.0}, self.network, "en"
        )
        self.assertIn(
            "Packet loss was detected. This can cause stuttering, disconnects and lag.",
            result,
        )

    def test_german_recommendations_are_available(self):
        result = build_recommendations(
            {"avg_ms": 200.0, "loss_percent": 0.0}, self.network, "de"
        )
        self.assertTrue(any("Latenz" in item for item in result))


if __name__ == "__main__":
    unittest.main()
