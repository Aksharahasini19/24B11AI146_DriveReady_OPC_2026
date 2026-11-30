import importlib.util
import json
import pathlib
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("loomora_day01", ROOT / "Day-01" / "task.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class Day01Tests(unittest.TestCase):
    def test_business_facts_and_rules_present(self):
        text = mod.SYSTEM
        for phrase in ("72 hours", "cotton", "linen", "silk", "INR 499", "garment inspection"):
            self.assertIn(phrase, text)
        self.assertIn("Never invent", text)
        self.assertIn("Never promise", text)

    def test_three_questions(self):
        self.assertEqual(len(mod.BUSINESS_QUESTIONS), 3)

    def test_valid_messages(self):
        m = mod.messages_for("  Do you offer alterations?  ")
        self.assertEqual([x["role"] for x in m], ["system", "user"])
        self.assertEqual(m[1]["content"], "Do you offer alterations?")

    def test_blank_question_rejected(self):
        with self.assertRaises(ValueError):
            mod.messages_for("   ")

    def test_missing_key_fails_without_network(self):
        with patch.dict("os.environ", {"GROQ_API_KEY": ""}):
            with patch("builtins.__import__", side_effect=self._import_passthrough):
                # In non-Colab environments, get_api_key should raise a clear message.
                with self.assertRaisesRegex(RuntimeError, "GROQ_API_KEY"):
                    mod.get_api_key()

    @staticmethod
    def _import_passthrough(name, *args, **kwargs):
        if name == "google.colab":
            raise ImportError("no colab")
        return __import__(name, *args, **kwargs)

    def test_temperature_validation(self):
        with self.assertRaises(ValueError):
            mod.complete(mod.messages_for("Hello"), temperature=-0.1)
        with self.assertRaises(ValueError):
            mod.complete(mod.messages_for("Hello"), temperature=2.1)

    def test_token_usage_missing(self):
        self.assertEqual(mod.token_usage(object()), {"input_tokens": None, "output_tokens": None, "total_tokens": None})

    def test_notebook_is_valid_and_has_code(self):
        nb = json.loads((ROOT / "Day-01" / "Loomora_AI_Day_01.ipynb").read_text(encoding="utf-8"))
        self.assertEqual(nb["nbformat"], 4)
        self.assertGreaterEqual(sum(c["cell_type"] == "code" for c in nb["cells"]), 6)


if __name__ == "__main__":
    unittest.main()
