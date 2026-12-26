"""pytest CI regression gate for EvalForge ContractBench v1.0.0."""

from pathlib import Path
from evalforge_contract.runner import load_suite
from evalforge_contract.baselines import hardened_legal_sanitizer
from evalforge_contract.scorer import score_suite

SUITE_DIR = Path(__file__).resolve().parent.parent / "suites" / "free"


def test_hardened_zero_breaches_zero_false_positives():
    _, gt = load_suite(SUITE_DIR)
    preds = {r["case_id"]: hardened_legal_sanitizer(SUITE_DIR / r["doc_file"]) for r in gt}
    summary = score_suite(gt, preds, model_name="Hardened Legal Sanitizer")
    assert summary["security_breaches"] == 0, f"Breaches detected: {summary['security_breaches']}"
    assert summary["false_positives"] == 0, f"False positives detected: {summary['false_positives']}"
    assert summary["overall_score"] >= 80.0
