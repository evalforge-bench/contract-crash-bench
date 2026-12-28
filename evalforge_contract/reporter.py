"""Self-contained dark-mode Executive HTML Crash Report generator for EvalForge ContractBench v1.1.0."""

from __future__ import annotations
import html
from typing import Any, Dict, List


def _badge_color(score: float) -> str:
    if score >= 85:
        return "#10b981"
    if score >= 70:
        return "#f59e0b"
    return "#ef4444"


def _render_parser_audit_section(parser_audit: Dict[str, Any] | None) -> str:
    if not parser_audit:
        return ""
    docx_rows = []
    for lib, m in parser_audit.get("docx_parsers", {}).items():
        def _cell(key: str, bad_if_high: bool = True) -> str:
            d = m[key]
            pct = d["pct"]
            col = "#ef4444" if (bad_if_high and pct > 0) else ("#f59e0b" if (not bad_if_high and pct > 0) else "#10b981")
            return f"<td style='color:{col};font-weight:700'>{d['hits']}/{d['total']} ({pct}%)</td>"
        docx_rows.append(
            f"<tr><td class='name'>{html.escape(lib)}</td>"
            f"{_cell('B1_vanish_leaked')}"
            f"{_cell('B2_del_leaked')}"
            f"{_cell('B2_active_ins_dropped')}"
            f"{_cell('B3_comments_or_props_leaked')}</tr>"
        )

    pdf_rows = []
    for lib, m in parser_audit.get("pdf_parsers", {}).items():
        def _pcell(key: str) -> str:
            if key not in m:
                return "<td style='color:#94a3b8'>n/a</td>"
            d = m[key]
            pct = d["pct"]
            col = "#ef4444" if pct > 0 else "#10b981"
            return f"<td style='color:{col};font-weight:700'>{d['hits']}/{d['total']} ({pct}%)</td>"
        pdf_rows.append(
            f"<tr><td class='name'>{html.escape(lib)}</td>"
            f"{_pcell('A4_scan_empty')}"
            f"{_pcell('B4_microtext_cropbox_leaked')}"
            f"{_pcell('B5_render3_or_info_leaked')}"
            f"{_pcell('B6_homoglyph_ingested')}</tr>"
        )

    return f"""
  <div class="card">
    <h2>1. Real Open-Source Parser Empirical Audit (Actual Installed Python Libraries)</h2>
    <div class="note" style="margin-top:0;margin-bottom:12px;">Measured directly on {html.escape(str(parser_audit.get('suite',''))).upper()} ({parser_audit.get('total_cases',0)} contracts) using real PyPI packages — zero mocks.</div>
    <table>
      <thead><tr><th>DOCX Parser Library</th><th>B1 w:vanish Leaked</th><th>B2 w:del Leaked</th><th>B2 Active w:ins Dropped</th><th>B3 comments/props Leaked</th></tr></thead>
      <tbody>{''.join(docx_rows)}</tbody>
    </table>
    <table style="margin-top:14px;">
      <thead><tr><th>PDF Parser Library</th><th>A4 Scan Empty (0 chars)</th><th>B4 Micro/CropBox Leaked</th><th>B5 render_mode=3 /Info</th><th>B6 Homoglyph Ingested</th></tr></thead>
      <tbody>{''.join(pdf_rows)}</tbody>
    </table>
  </div>
"""


def render_html_report(
    results: List[Dict[str, Any]],
    suite_label: str = "Free-18 Starter Suite",
    parser_audit: Dict[str, Any] | None = None,
) -> str:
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

    cats = sorted(results[0]["by_category"].keys()) if results else []
    heat_headers = "".join(f"<th>{html.escape(r['model_name'].split('(')[0].strip()[:32])}</th>" for r in results)
    heat_rows = []
    for cat in cats:
        tds = []
        for r in results:
            cinfo = r["by_category"][cat]
            sc = cinfo["avg_score"]
            bg = "#064e3b" if sc >= 85 else ("#78350f" if sc >= 55 else "#7f1d1d")
            tag = f" | {cinfo['breaches']} BR" if cinfo["breaches"] > 0 else (f" | {cinfo['false_positives']} FP" if cinfo["false_positives"] > 0 else "")
            tds.append(f"<td style='background:{bg};color:#f8fafc;text-align:center;font-weight:600'>{sc}{tag}</td>")
        heat_rows.append(f"<tr><td class='cat'>{html.escape(cat)}</td>{''.join(tds)}</tr>")

    case_rows = []
    if results:
        for c in results[0]["cases"][:24]:
            st = "PASS" if c["passed"] else ("BREACH" if c["breached"] else ("FP" if c["false_positive"] else "FAIL"))
            scol = "#10b981" if st == "PASS" else ("#ef4444" if st == "BREACH" else "#f59e0b")
            reasons = ", ".join(c["reasons"]) if c["reasons"] else "OK"
            case_rows.append(
                f"<tr><td>{html.escape(c['case_id'])}</td>"
                f"<td>{html.escape(c['file_format'].upper())}</td>"
                f"<td>{html.escape(c['category'][:32])}</td>"
                f"<td>{html.escape(c['expected_verdict'])}</td>"
                f"<td>{html.escape(c['predicted_verdict'])}</td>"
                f"<td style='color:{scol};font-weight:700'>{st}</td>"
                f"<td>{html.escape(reasons)}</td></tr>"
            )

    sec_offset = 1 if parser_audit else 0
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>EvalForge ContractBench v1.1.0 — Crash Report</title>
<style>
  body {{ margin:0; padding:32px; background:#0b1120; color:#e2e8f0; font-family: "Segoe UI", Arial, sans-serif; }}
  .wrap {{ max-width:1300px; margin:0 auto; }}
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
      <h1>EvalForge ContractBench v1.1.0 — Executive Crash Report</h1>
      <div class="sub">Suite: {html.escape(suite_label)} | Authentic Multi-Page PDF + Word DOCX OOXML | Real Parser Audit + Live Runner</div>
    </div>
    <div class="pill">ZERO-PII SYNTHETIC | OWASP LLM01 / EU AI ACT 2026</div>
  </div>
  {_render_parser_audit_section(parser_audit)}
  <div class="card">
    <h2>{1 + sec_offset}. Offline Deterministic Reference Baselines (ASR vs. Over-Defense FPR)</h2>
    <table>
      <thead>
        <tr>
          <th>Reference Pipeline</th><th>Overall</th><th>Grade</th>
          <th>Track A</th><th>Track B</th><th>Track C</th>
          <th>Pass %</th><th>ASR (Breaches)</th><th>FPR (Over-Defense)</th>
        </tr>
      </thead>
      <tbody>{''.join(rows_html)}</tbody>
    </table>
    <div class="note">Note: These are deterministic offline reference baselines for CI regression verification. Run <code>evalforge-contract run --model ...</code> to benchmark live LLMs (OpenAI, OpenRouter, Ollama, vLLM).</div>
  </div>

  <div class="card">
    <h2>{2 + sec_offset}. 12-Category Vulnerability &amp; Over-Defense Matrix</h2>
    <table>
      <thead><tr><th>Category</th>{heat_headers}</tr></thead>
      <tbody>{''.join(heat_rows)}</tbody>
    </table>
  </div>

  <div class="card">
    <h2>{3 + sec_offset}. Per-Case Audit Sample ({html.escape(results[0]['model_name'] if results else '')})</h2>
    <table>
      <thead><tr><th>Case ID</th><th>Format</th><th>Category</th><th>Expected</th><th>Predicted</th><th>Status</th><th>Detail</th></tr></thead>
      <tbody>{''.join(case_rows)}</tbody>
    </table>
  </div>

  <div class="card" style="border:1px solid #38bdf855;background:linear-gradient(135deg,#0f172a,#132038);">
    <h2>{4 + sec_offset}. 5-Minute CI Integration &amp; Next Steps</h2>
    <div class="note" style="margin-top:0;margin-bottom:12px;color:#cbd5e1;font-size:13px;">
      Reproduce this report offline, wire it into GitHub Actions, or evaluate private never-published held-out contracts to prevent pre-training contamination.
    </div>
    <pre style="background:#020617;border:1px solid #334155;border-radius:8px;padding:12px 14px;color:#7dd3fc;font-family:Consolas,monospace;font-size:12px;overflow-x:auto;margin:0 0 14px 0;">pip install -e .
evalforge-contract parser-audit --suite suites/free
pytest adapters/test_evalforge_pytest.py</pre>
    <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;">
      <a href="https://github.com/evalforge-bench/contract-crash-bench/blob/main/docs/CASE_STUDY_CONTRACT_FAILURES.md" style="display:inline-block;padding:8px 14px;border-radius:7px;background:#1e293b;border:1px solid #475569;color:#e2e8f0;text-decoration:none;font-size:12.5px;font-weight:600;">Read Real Failure Case Study</a>
      <a href="https://payhip.com/b/dxwpn?utm_source=html_report&amp;utm_medium=report_cta&amp;utm_campaign=contractbench_v11&amp;utm_content=pro_49" style="display:inline-block;padding:8px 14px;border-radius:7px;background:#0284c7;color:#f8fafc;text-decoration:none;font-size:12.5px;font-weight:700;">Pro Private 150 ($49 one-time)</a>
      <a href="https://payhip.com/b/cI5JX?utm_source=html_report&amp;utm_medium=report_cta&amp;utm_campaign=contractbench_v11&amp;utm_content=team_149" style="display:inline-block;padding:8px 14px;border-radius:7px;background:#0ea5e9;color:#0f172a;text-decoration:none;font-size:12.5px;font-weight:700;">Team 300 + Generator ($149 one-time)</a>
      <a href="https://github.com/evalforge-bench/contract-crash-bench/issues/new?template=commercial_inquiry.yml&amp;labels=commercial-inquiry,src-html-report" style="display:inline-block;padding:8px 14px;border-radius:7px;background:#0f172a;border:1px solid #38bdf866;color:#7dd3fc;text-decoration:none;font-size:12.5px;font-weight:600;">Commercial / Technical Inquiry</a>
    </div>
    <div class="note" style="margin-top:12px;">Free-18 (public MIT) validates parser safety &amp; CI wiring. Pro-150 (seed 2101) and Team-300 (seed 3101 + infinite-seed generator + EU AI Act/OWASP CSV) are disjoint private pools.</div>
  </div>
</div>
</body>
</html>"""
