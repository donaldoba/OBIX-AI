"""Replay model requests without downloading the model."""
import json
import unittest
from unittest.mock import patch
import agent


def request(part):
    return json.dumps({"tool": "lookup_price", "part": part})


class Checks(unittest.TestCase):
    def check_price(self, question, part, expected):
        with patch.object(agent, "generate", create=True, side_effect=[request(part), "mock response"]):
            result = agent.ask(question)
            self.assertEqual(result["part"], part)
            if expected is None:
                self.assertEqual(result["error"], "Part not found")
            else:
                self.assertEqual(result["price_fcfa"], expected)

    def test_esp(self):
        self.check_price("How much is an ESP32?", "ESP32", 5000)

    def test_arduino(self):
        self.check_price("What is the price of Arduino Uno?", "Arduino Uno", 7500)

    def test_french(self):
        self.check_price("Combien coûte le SG90 ?", "SG90", 2000)

    def test_missing(self):
        self.check_price("How much is a Raspberry Pi?", "Raspberry Pi", None)

    def test_sensor(self):
        self.check_price("Can you tell me the cost of an HC-SR04?", "HC-SR04", 1500)

    def test_greetings(self):
        with patch.object(agent, "lookup_price") as lookup:
            for q in ["Hello how are you", "Hello, how are you?", "Bonjour", "What is an ESP32?"]:
                self.assertIsNone(agent.ask(q))
            lookup.assert_not_called()

    def test_mixed(self):
        self.check_price("Hello, how much is an ESP32?", "ESP32", 5000)

    def test_invented(self):
        with patch.object(agent, "lookup_price") as lookup, patch.object(
            agent, "generate", create=True, return_value=request("SG90")
        ):
            for q in ["What is the price?", "How much is an ESP32?", "Price of SG90-Pro?"]:
                self.assertIsNone(agent.ask(q))
            lookup.assert_not_called()

    def test_incomplete(self):
        with patch.object(agent, "lookup_price") as lookup, patch("builtins.print") as output:
            agent.ask("What is the price?")
            self.assertIn("Which part?", output.call_args.args[0])
            lookup.assert_not_called()

    def test_empty_model_part(self):
        with patch.object(agent, "lookup_price") as lookup, patch("builtins.print") as output, patch.object(
            agent, "generate", create=True, return_value=request("")
        ):
            agent.ask("Can you check the price?")
            self.assertIn("Which part?", output.call_args.args[0])
            lookup.assert_not_called()

    def test_scope(self):
        with patch.object(agent, "lookup_price") as lookup, patch("builtins.print") as output:
            agent.ask("What is an ESP32?")
            self.assertIn("only look up component prices", output.call_args.args[0])
            lookup.assert_not_called()
