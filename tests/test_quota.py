import unittest

import llm_quota as quota


class TestParsers(unittest.TestCase):
    def test_deepseek(self):
        body = {"balance_infos": [{"total_balance": "100.00",
                                   "granted_balance": "10.00"}]}
        self.assertIn("¥100.00", quota.deepseek(body))

    def test_moonshot(self):
        body = {"data": {"available_balance": "5.5", "total_balance": "20"}}
        self.assertIn("¥5.5", quota.moonshot(body))

    def test_minimax(self):
        body = {"remains": [{"name": "model-a", "remains": 88}]}
        self.assertIn("model-a: 88", quota.minimax(body))

    def test_openrouter_unlimited(self):
        body = {"usage": 3.2}
        self.assertIn("unlimited", quota.openrouter(body))

    def test_openrouter_limited(self):
        body = {"usage": 3.2, "limit": 20}
        self.assertIn("$3.20 / $20.00", quota.openrouter(body))


class TestCustomField(unittest.TestCase):
    def test_field_path(self):
        body = {"data": {"balance": 42}}
        self.assertEqual(quota.parse_field(body, "data.balance"), "42")

    def test_missing_field(self):
        with self.assertRaises(KeyError):
            quota.parse_field({"data": {}}, "data.nope")


if __name__ == "__main__":
    unittest.main()
