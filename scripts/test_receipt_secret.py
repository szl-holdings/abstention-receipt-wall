"""Offline regression: exercise the actual ask function without Gradio or external calls."""
import ast
import hashlib
import hmac
import json
import re
import time
import unittest
from pathlib import Path
from unittest.mock import Mock


class ReceiptSecretTests(unittest.TestCase):
    def load(self, key):
        source = Path(__file__).resolve().parents[1] / "app.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        ask = next(node for node in tree.body
                   if isinstance(node, ast.FunctionDef) and node.name == "ask")
        scope = dict(SECRET=key, SCHEMA="szl.abstention-receipt/v1",
                     MODEL="fixture-model", ESTIMATOR="fixture-estimator",
                     ABSTAIN_BELOW=50, time=time, hashlib=hashlib, hmac=hmac,
                     json=json, re=re, brain_call=Mock(side_effect=["answer", "80"]),
                     ledger=Mock(), wall_rows=Mock(return_value=[]))
        exec(compile(ast.Module(body=[ask], type_ignores=[]), str(source), "exec"), scope)
        return scope

    def test_missing_or_blank_key_refuses_before_any_external_call(self):
        for key in ("", " ", "\t\n"):
            with self.subTest(key=repr(key)):
                scope = self.load(key)
                receipt, rows = scope["ask"]("fixture")
                self.assertEqual(receipt["decision"], "ERROR_FAIL_CLOSED")
                self.assertEqual(receipt["error"], "RECEIPT_SIGNING_UNAVAILABLE")
                self.assertNotIn("hmac_sha256", receipt)
                self.assertEqual(rows, [])
                for name in ("brain_call", "ledger", "wall_rows"):
                    scope[name].assert_not_called()

    def test_unconfigured_empty_prompt_never_reads_wall(self):
        for prompt in ("", "  ", None):
            with self.subTest(prompt=prompt):
                scope = self.load("")
                receipt, rows = scope["ask"](prompt)
                self.assertEqual(receipt["error"], "RECEIPT_SIGNING_UNAVAILABLE")
                self.assertEqual(rows, [])
                for name in ("brain_call", "ledger", "wall_rows"):
                    scope[name].assert_not_called()

    def test_configured_key_preserves_receipt_contract(self):
        scope = self.load("offline-fixture-key")
        receipt, _ = scope["ask"]("fixture")
        expected = hmac.new(b"offline-fixture-key",
                            (receipt["receipt_id"] + receipt["receipt_sha256"]).encode(),
                            hashlib.sha256).hexdigest()
        self.assertEqual(receipt["hmac_sha256"], expected)
        self.assertEqual(receipt["decision"], "ANSWERED")
        self.assertEqual(receipt["ledger"], "LEDGERED")
        scope["ledger"].assert_called_once()
        self.assertEqual(scope["brain_call"].call_count, 2)


if __name__ == "__main__":
    unittest.main()
