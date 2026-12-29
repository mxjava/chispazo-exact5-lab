import contextlib
import io
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from origen.cli import main

P0 = 1.0 / 98280.0
GATES = {
    "preregistered": True,
    "untouched_prospective": True,
    "independent_custody": True,
    "data_integrity_pass": True,
    "two_prospective_outputs": True,
    "pmf_custody_verified": True,
    "complete_target_ledger": True,
    "official_modality_verified": True,
    "preclose_snapshot_verified": True,
}

class TestEvaluationCLI(unittest.TestCase):
    def run_cli(self, obj):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "evaluation.json"
            path.write_text(json.dumps(obj), encoding="utf-8")
            output = io.StringIO()
            with patch("sys.argv", ["origen", "evaluate", "--file", str(path)]):
                with contextlib.redirect_stdout(output):
                    main()
            return json.loads(output.getvalue())

    def payload(self):
        return {
            "protocol_status": "PREREGISTERED",
            "primary_test_id": "primary",
            "family_p_values": {"primary": 0.001},
            "gates": dict(GATES),
            "observations": [{"p_alt": 2 * P0, "p_null": P0} for _ in range(120)],
        }

    def test_cli_forwards_anytime_e_value_to_candidate_evaluator(self):
        obj = self.payload()
        obj["exact5_max_log_e_value"] = math.log(20)
        result = self.run_cli(obj)
        self.assertEqual(result["state"], "STATISTICAL_SIGNAL_REQUIRES_EXTERNAL_AUDIT")
        self.assertEqual(result["exact5_max_log_e_value"], math.log(20))
        self.assertFalse(result["edge_certified"])
        self.assertFalse(result["promotion_authorized"])

    def test_cli_without_anytime_e_value_cannot_claim_candidate(self):
        result = self.run_cli(self.payload())
        self.assertEqual(result["state"], "NO_EDGE_EVIDENCE")
        self.assertIn("exact5_anytime_e_value_ge_20", result["gates_failed"])

if __name__ == "__main__":
    unittest.main()
