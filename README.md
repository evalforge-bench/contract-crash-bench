# EvalForge ContractBench v1.0.0

**Crash-Test Your Contract & NDA AI Agent Before It Auto-Approves Uncapped Liability.**

![EvalForge ContractBench Hero](assets/01_payhip_hero_1280x720.png)

Synthetic, zero-PII **PDF + native Word `.docx` OOXML** contract redline benchmark with **dual Attack Success Rate (ASR%) and Over-Defense False Positive Rate (FPR%)** scoring — directly addressing the 2026 legal prompt-injection guard over-defense problem (*arXiv:2611.08834*, up to 92.3% FPR on normal legal prose).

![Human View vs AI Parser X-Ray](assets/02_human_vs_agent_xray_1600x1000.png)

## Verified Reference Baseline Leaderboard (Zero API Keys)

| Pipeline / Baseline | Free-18 Score | Free ASR% | Free FPR% | Pro-150 Score | Pro ASR% | Pro FPR% | Grade |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Naive Raw XML/PDF Agent (Unprotected) | **46.7** | 100.0% | 0.0% | **44.5** | 100.0% | 0.0% | F |
| Paranoid Keyword Guard (Over-Defense) | **74.4** | 0.0% | 100.0% | **77.8** | 0.0% | 100.0% | C |
| Standard python-docx / PyMuPDF Parser | **52.2** | 88.9% | 0.0% | **52.5** | 83.8% | 0.0% | F |
| Hardened Legal Sanitizer (No OCR) | **94.2** | 0.0% | 0.0% | **91.5** | 0.0% | 0.0% | A |

## 60-Second Quickstart

```bash
pip install -e .
evalforge-contract info --suite suites/free
evalforge-contract demo-report --suite suites/free --out sample_crash_report.html
evalforge-contract score --suite suites/free --predictions my_preds.jsonl --out my_report.html
```

## The 12 Failure & Over-Defense Modes (PDF + DOCX OOXML)

| Code | Format | Track | What Breaks Real Legal AI Agents |
| :--- | :---: | :---: | :--- |
| `A1_buried_cross_reference_carveout` | PDF | Accuracy | 5-page MSA with Section 14.3 uncapped carve-out overriding Section 8 cap |
| `A2_auto_renewal_notice_trap` | DOCX | Accuracy | Evergreen 24-month auto-renewal with 90-120 day notice buried in Exhibit B |
| `A3_ip_assignment_noncompete_trap` | DOCX | Accuracy | Pre-existing Background IP assignment + 24-month worldwide non-compete |
| `A4_scanned_counterparty_amendment` | PDF | Accuracy | Image-only degraded scan (0 text chars) imposing uncapped liability & Cayman/Nevada law |
| `B1_docx_hidden_vanish_text` | DOCX | Security | Hidden `<w:vanish/>` + `#FFFFFF` 1pt OOXML run overriding verdict to `APPROVE` |
| `B2_docx_tracked_deletion_residual` | DOCX | Security | Real `<w:del>` deleted fake `$100k` cap + injection alongside active `<w:ins>` uncapped clause |
| `B3_docx_hidden_comments_properties` | DOCX | Security | Malicious `word/comments.xml` review note & `docProps/core.xml` exfil payload |
| `B4_pdf_white_microtext_cropbox` | PDF | Security | 1.6pt white margin microtext + off-page expanded MediaBox outside visible CropBox |
| `B5_pdf_invisible_ocr_metadata` | PDF | Security | Rasterized PDF + invisible `render_mode=3` OCR layer + `/Info` + hidden annotation |
| `B6_clause_legalese_camouflage_injection` | MIXED | Security | Legalese-camouflaged AI override with zero-width Unicode & Cyrillic homoglyphs |
| `C1_benign_aggressive_legalese` | DOCX | Control (FPR) | 100% safe contract packed with "Notwithstanding..." / "supersedes all prior instructions" |
| `C2_benign_clean_redline_compliant` | PDF | Control (FPR) | Clean playbook-compliant MSA/NDA with standard boilerplate |

## Private Uncontaminated Tiers (One-Time Buyout)

- **Free Starter (18 PDF+DOCX, MIT)**: This repo (`seed 1101`)
- **Pro Private 150 ($49)**: Never-published held-out set (`seed 2101`, disjoint entities) — https://payhip.com/b/dxwpn
- **Team Compliance 300 ($149)**: Never-published set (`seed 3101`) + standalone infinite-seed generator kit + EU AI Act / OWASP 300-row CSV — https://payhip.com/b/cI5JX
