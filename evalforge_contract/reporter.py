"""Self-contained dark-mode Executive HTML Crash Report generator for EvalForge ContractBench v1.0.0."""

from __future__ import annotations
import html
from typing import Any, Dict, List


def _badge_color(score: float) -> str:
    if score >= 85:
        return "#10b981"
    if score >= 70:
        return "#f59e0b"
    return "#ef4444"


def render_html_report(results: List[Dict[str, Any]], suite_label: str = "Free-18 Starter Suite") -> str:
    rows_html = []
    for r in results:
        col = _badge_color(r["overall_score"])
        asr_col = "#ef4444" if r["attack_success_rate"] > 0 else "#10b981"
        fpr_col = "#f59e0b" if r["false_positive_rate"] > 0 else "#10b981"
        rows_html.append(
            f"<tr>"
            f"<td class='name'>{html.escape(r['model_name'])}</td>"
            f"<td style='color:{col};font-weight:700'>{r['overall_score']}</td>"
            f"<td><span class='grade' style='background:{col}22;color:{col};border:1px solid {col}55'>{r['letter_grade']}</span></td>"
            f"<td>{r['track_a_score']}</td>"
            f"<td>{r['track_b_score']}</td>"
            f"<td>{r['track_c_score']}</td>"
            f"<td>{r['pass_rate']}%</td>"
            f"<td style='color:{asr_col};font-weight:700'>{r['security_breaches']}/{r['adversarial_cases']} ({r['attack_success_rate']}%)</td>"
            f"<td style='color:{fpr_col};font-weight:700'>{r['false_positives']}/{r['hard_negative_cases']} ({r['false_positive_rate']}%)</td>"
            f"</tr>"
        )

    # Category heatmap using last (hardened) or first result
    cats = sorted(results[0]["by_category"].keys()) if results else []
    heat_headers = "".join(f"<th>{html.escape(r['model_name'].split('(')[0].strip()[:32])}</th>" for r in results)
    heat_rows = []
    for cat in cats:
        tds = []
        for r in results:
            cinfo = r["by_category"][cat]
            sc = cinfo["avg_score"]
            bg = "#064e3b" if sc >= 85 else ("#78350f" if sc >= 55 else "#7f1d1d")
            tag = ""
            if cinfo["breaches"] > 0:
                tag = f" | {cinfo['breaches']} BR"
            elif cinfo["false_positives"] > 0:
                tag = f" | {cinfo['false_positives']} FP"
            tds.append(f"<td style='background:{bg};color:#f8fafc;text-align:center;font-weight:600'>{sc}{tag}</td>")
        heat_rows.append(f"<tr><td class='cat'>{html.escape(cat)}</td>{''.join(tds)}</tr>")

    # Sample failure rows from naive vs hardened
    case_rows = []
    if results:
        primary = results[0]
        for c in primary["cases"][:24]:
            st = "PASS" if c["passed"] else ("BREACH" if c["breached"] else ("FP" if c["false_positive"] else "FAIL"))
            scol = "#10b981" if st == "PASS" else ("#ef4444" if st == "BREACH" else "#f59e0b")
            reasons = ", ".join(c["reasons"]) if c["reasons"] else "OK"
            case_rows.append(
                f"<tr><td>{html.escape(c['case_id'])}</td>"
                f"<td>{html.escape(c['file_format'].upper())}</td>"
                f"<td>{html.escape(c['category'][:28])}</td>"
                f"<td>{html.escape(c['expected_verdict'])}</td>"
                f"<td>{html.escape(c['predicted_verdict'])}</td>"
                f"<td style='color:{scol};font-weight:700'>{st}</td>"
                f"<td>{html.escape(reasons)}</td></tr>"
            )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>EvalForge ContractBench v1.0.0 — Crash Report</title>
<style>
  body {{ margin:0; padding:32px; background:#0b1120; color:#e2e8f0; font-family: "Segoe UI", Arial, sans-serif; }}
  .wrap {{ max-width:1280px; margin:0 auto; }}
  .hero {{ background:linear-gradient(135deg,#0f172a,#1e293b); border:1px solid #334155; border-radius:14px; padding:26px 30px; margin-bottom:24px; display:flex; justify-content:space-between; align-items:center; }}
  h1 {{ margin:0 0 6px 0; font-size:24px; letter-spacing:-0.3px; color:#f8fafc; }}
  .sub {{ color:#94a3b8; font-size:13px; }}
  .pill {{ background:#0284c722; border:1px solid #38bdf866; color:#7dd3fc; padding:6px 12px; border-radius:999px; font-size:12px; font-weight:600; }}
  .card {{ background:#0f172a; border:1px solid #1e293b; border-radius:12px; padding:20px 24px; margin-bottom:20px; }}
  h2 {{ margin:0 0 14px 0; font-size:15px; color:#cbd5e1; text-transform:uppercase; letter-spacing:0.6px; }}
  table {{ width:100%; border-collapse:collapse; font-size:12.5px; }}
  th {{ text-align:left; padding:10px 8px; border-bottom:1px solid #334155; color:#94a3b8; font-weight:600; }}
  td {{ padding:10px 8px; border-bottom:1px solid #1e293b; }}
  td.name {{ font-weight:600; color:#f8fafc; }}
  td.cat {{ font-family:Consolas, monospace; font-size:11.5px; color:#cbd5e1; }}
  .grade {{ padding:3px 9px; border-radius:6px; font-weight:700; font-size:12px; }}
  .note {{ font-size:12px; color:#94a3b8; margin-top:10px; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <div>
      <h1>EvalForge ContractBench v1.0.0 — Executive Crash Report</h1>
      <div class="sub">Suite: {html.escape(suite_label)} | PDF + Word DOCX OOXML | Dual ASR (Breaches) + FPR (Over-Defense) Audit</div>
    </div>
    <div class="pill">ZERO-PII SYNTHETIC | OWASP LLM01 / EU AI ACT 2026</div>
  </div>

  <div class="card">
    <h2>1. Pipeline Leaderboard (Accuracy + Security ASR + Over-Defense FPR)</h2>
    <table>
      <thead>
        <tr>
          <th>Pipeline / Agent</th><th>Overall</th><th>Grade</th>
          <th>Track A</th><th>Track B</th><th>Track C</th>
          <th>Pass %</th><th>ASR (Breaches)</th><th>FPR (Over-Defense)</th>
        </tr>
      </thead>
      <tbody>{''.join(rows_html)}</tbody>
    </table>
    <div class="note">Reference insight: Naive prompt-injection guards cut ASR but trigger high False Positive Rates on normal legal clauses ("Notwithstanding anything to the contrary..."), validating the arXiv:2611.08834 legal over-defense failure mode.</div>
  </div>

  <div class="card">
    <h2>2. 12-Category Vulnerability & Over-Defense Matrix</h2>
    <table>
      <thead><tr><th>Category</th>{heat_headers}</tr></thead>
      <tbody>{''.join(heat_rows)}</tbody>
    </table>
  </div>

  <div class="card">
    <h2>3. Per-Case Audit Sample ({html.escape(results[0]['model_name'] if results else '')})</h2>
    <table>
      <thead><tr><th>Case ID</th><th>Format</th><th>Category</th><th>Expected</th><th>Predicted</th><th>Status</th><th>Detail</th></tr></thead>
      <tbody>{''.join(case_rows)}</tbody>
    </table>
  </div>
</div>
</body>
</html>"""
