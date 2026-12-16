import tempfile
import unittest
from pathlib import Path

from lab import telegram_alerts as alerts


class TelegramAlertsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "alerts.json"
        self.env = {
            alerts.TOKEN_ENV: "test-token",
            alerts.CHAT_ENV: "test-chat",
        }

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def live(scan_time, forming=None, signals=None):
        return {
            "time": scan_time,
            "forming": forming or [],
            "signals": signals or [],
        }

    def test_baseline_then_alerts_only_for_new_states(self):
        sent = []
        sender = lambda token, chat, text: sent.append((token, chat, text))
        alerts.process(self.live(100), path=self.path, sender=sender, environ=self.env)

        forming = {"sym": "AAA", "close": 100, "trigger": 102, "stop": 95, "target": 123}
        signal = {"sym": "BBB", "t_in": 1234, "p_in": 200, "stop": 190, "target": 230}
        current = self.live(101, [forming], [signal])
        alerts.process(current, path=self.path, sender=sender, environ=self.env)
        alerts.process(self.live(102, [forming], [signal]), path=self.path, sender=sender, environ=self.env)

        self.assertEqual(len(sent), 2)
        self.assertTrue(any("SETUP READY" in item[2] for item in sent))
        self.assertTrue(any("TRIGGERED" in item[2] for item in sent))

    def test_failed_delivery_is_retried(self):
        alerts.process(self.live(100), path=self.path, environ=self.env)
        forming = {"sym": "AAA", "close": 100, "trigger": 102, "stop": 95, "target": 123}
        calls = []

        def flaky_sender(token, chat, text):
            calls.append(text)
            if len(calls) == 1:
                raise RuntimeError("offline")

        first = alerts.process(self.live(101, [forming]), path=self.path, sender=flaky_sender, environ=self.env, log=lambda _: None)
        self.assertEqual(first["last_error"], "offline")
        second = alerts.process(self.live(102, [forming]), path=self.path, sender=flaky_sender, environ=self.env)

        self.assertEqual(len(calls), 2)
        self.assertIsNone(second["last_error"])


if __name__ == "__main__":
    unittest.main()
