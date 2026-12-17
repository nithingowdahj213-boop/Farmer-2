"""End-to-end tests for data loading, ML prediction, chatbot flows, and HTTP APIs."""

from __future__ import annotations

import json
import threading
import unittest
import urllib.request

from src.chatbot import FarmerSupportChatbot
from src.data_store import SupportDataStore
from src.model import DistressPredictor
from src.server import create_server


class FarmerDistressSystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.store = SupportDataStore()
        cls.predictor = DistressPredictor(cls.store)
        cls.bot = FarmerSupportChatbot(cls.store, cls.predictor)

    def test_datasets_loaded(self) -> None:
        self.assertEqual(len(self.store.farmers), 160)
        self.assertEqual(len(self.store.weather_by_region), 8)
        self.assertEqual(len(self.store.prices_by_crop_region), 24)
        self.assertGreaterEqual(len(self.store.knowledge["schemes"]), 5)
        self.assertGreaterEqual(len(self.store.knowledge["helplines"]), 4)

    def test_model_metrics_and_ordering(self) -> None:
        metrics = self.predictor.metrics
        self.assertIsNotNone(metrics)
        self.assertGreaterEqual(metrics.accuracy, 0.75)
        self.assertGreaterEqual(metrics.f1_score, 0.75)

        high_stress = self.predictor.predict({
            "region": "Vidarbha (MH)",
            "primary_crop": "Cotton",
            "farm_size_acres": 1.5,
            "irrigation_type": "Rainfed",
            "insurance_enrolled": 0,
            "crop_loss_pct": 70.0,
            "input_cost_spike_pct": 35.0,
            "debt_to_income_ratio": 2.4,
        })
        low_stress = self.predictor.predict({
            "region": "Punjab Plains (PB)",
            "primary_crop": "Wheat",
            "farm_size_acres": 8.0,
            "irrigation_type": "Canal/Drip",
            "insurance_enrolled": 1,
            "crop_loss_pct": 5.0,
            "input_cost_spike_pct": 8.0,
            "debt_to_income_ratio": 0.3,
        })
        self.assertGreater(high_stress["distress_probability"], low_stress["distress_probability"])
        self.assertIn(high_stress["risk_tier"], {"High", "Critical"})
        self.assertEqual(low_stress["risk_tier"], "Low")
        self.assertTrue(len(high_stress["recommended_schemes"]) >= 1)

    def test_chatbot_multiturn_triage(self) -> None:
        sid = "test-triage"
        r1 = self.bot.reply("Assess my farm risk", session_id=sid)
        self.assertEqual(r1["intent"], "triage_question")

        r2 = self.bot.reply("Marathwada, Soybean", session_id=sid)
        self.assertEqual(r2["intent"], "triage_question")

        r3 = self.bot.reply("60% crop loss, 2 lakh loan, rainfed, no insurance", session_id=sid)
        self.assertEqual(r3["intent"], "live_assessment")
        self.assertIn("assessment", r3)
        self.assertIn(r3["assessment"]["risk_tier"], {"High", "Critical"})

    def test_chatbot_oneshot_and_lookup(self) -> None:
        r_one = self.bot.reply(
            "My cotton crop in Vidarbha failed with 65% loss and I have a 2 lakh loan and no insurance",
            session_id="test-one",
        )
        self.assertEqual(r_one["intent"], "live_assessment")
        self.assertEqual(r_one["assessment"]["region"], "Vidarbha (MH)")

        r_lookup = self.bot.reply("Check farmer F105", session_id="test-lookup")
        self.assertEqual(r_lookup["intent"], "farmer_assessment")
        self.assertEqual(r_lookup["assessment"]["farmer_id"], "F105")

    def test_chatbot_crisis_and_domain_queries(self) -> None:
        r_crisis = self.bot.reply("I feel hopeless and want to give up on life", session_id="test-crisis")
        self.assertEqual(r_crisis["intent"], "crisis_support")
        self.assertTrue(r_crisis.get("crisis_alert"))
        self.assertIn("14416", r_crisis["reply"])

        r_weather = self.bot.reply("Check Vidarbha weather", session_id="test-w")
        self.assertEqual(r_weather["intent"], "weather_report")

        r_price = self.bot.reply("What is the mandi price for Onion?", session_id="test-p")
        self.assertEqual(r_price["intent"], "price_report")

        r_high = self.bot.reply("Show highest risk farmers", session_id="test-h")
        self.assertEqual(r_high["intent"], "high_risk_list")
        self.assertEqual(len(r_high["farmers"]), 5)

    def test_http_server_endpoints(self) -> None:
        server, _ = create_server(host="127.0.0.1", port=0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{port}"

            with urllib.request.urlopen(f"{base}/") as resp:
                html = resp.read().decode("utf-8")
                self.assertEqual(resp.status, 200)
                self.assertIn("KisanSahay", html)

            with urllib.request.urlopen(f"{base}/api/health") as resp:
                health = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(health["status"], "ok")
                self.assertEqual(health["farmer_count"], 160)

            with urllib.request.urlopen(f"{base}/api/overview") as resp:
                overview = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(overview["total_farmers"], 160)
                self.assertTrue(len(overview["top_farmers"]) > 0)

            req_chat = urllib.request.Request(
                f"{base}/api/chat",
                data=json.dumps({"message": "Check farmer F110", "session_id": "http-1"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_chat) as resp:
                chat_res = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(chat_res["intent"], "farmer_assessment")
                self.assertEqual(chat_res["assessment"]["farmer_id"], "F110")

            req_pred = urllib.request.Request(
                f"{base}/api/predict",
                data=json.dumps({
                    "region": "Coastal Odisha (OD)",
                    "primary_crop": "Paddy (Rice)",
                    "crop_loss_pct": 55,
                    "debt_to_income_ratio": 1.8,
                    "insurance_enrolled": 0,
                }).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_pred) as resp:
                pred_res = json.loads(resp.read().decode("utf-8"))
                self.assertIn("risk_tier", pred_res)
                self.assertIn("recommended_schemes", pred_res)
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
