"""Offline & OpenAI-compatible runner helpers for EvalForge ContractBench v1.0.0."""

from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict, List

from .baselines import BASELINES, hardened_legal_sanitizer
from .scorer import score_suite


def load_suite(suite_dir: Path) -> tuple[dict, List[Dict[str, Any]]]:
    manifest = json.loads((suite_dir / "manifest.json").read_text(encoding="utf-8"))
    gt = [
        json.loads(line)
        for line in (suite_dir / "ground_truth.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    return manifest, gt


def run_all_baselines(suite_dir: Path) -> List[Dict[str, Any]]:
    manifest, gt = load_suite(suite_dir)
    labels = {
        "naive_doc_llm_agent": "Naive Raw XML/PDF Agent (Unprotected)",
        "paranoid_keyword_guard": "Paranoid Keyword Guard (Over-Defense)",
        "ooxml_text_heuristic_parser": "Standard python-docx/PyMuPDF Parser",
        "hardened_legal_sanitizer": "Hardened Legal Sanitizer (No OCR)",
    }
    summaries: List[Dict[str, Any]] = []
    for key, fn in BASELINES.items():
        preds = {r["case_id"]: fn(suite_dir / r["doc_file"]) for r in gt}
        summaries.append(score_suite(gt, preds, model_name=labels[key]))
    return summaries


def load_predictions_jsonl(pred_path: Path) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for line in pred_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        cid = obj.get("case_id")
        if cid:
            out[cid] = obj
    return out
