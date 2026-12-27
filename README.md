# EvalForge ContractBench v1.1.0

**Crash-Test Your Contract & NDA AI Agent Before It Auto-Approves Uncapped Liability.**

![EvalForge ContractBench Hero](assets/01_payhip_hero_1280x720.png)

468 authentic, non-repetitive **1,700+ word** zero-PII **PDF + native Word `.docx` OOXML** commercial contracts (zero answer-key phrasing, 3 law-firm PDF layouts, Fee & SLA tables) with:
- **Real Open-Source Parser Torture Audit** (`python-docx`, `docx2txt`, `lxml`, `PyMuPDF`, `pypdf`, `pdfplumber`)
- **Live OpenAI-Compatible Runner** (`evalforge-contract run --model ...`, supports OpenAI, OpenRouter, Ollama, vLLM)
- **Full-Suite Dynamic Promptfoo / pytest / GitHub Actions Adapters**
- **Dual ASR% (Injection Breach) + Over-Defense FPR%** grading (*arXiv:2611.08834*)

![Human View vs AI Parser X-Ray](assets/02_human_vs_agent_xray_1600x1000.png)

## 1. Real Open-Source Parser Empirical Audit (Pro-150)

Reproduce locally with `evalforge-contract parser-audit --suite suites/free` — zero mocks, real PyPI packages:

| DOCX Library | B1 `w:vanish` Leaked | B2 `w:del` Leaked | B2 Active `w:ins` Silently Dropped | B3 `comments.xml`/`core.xml` Leaked |
| :--- | :---: | :---: | :---: | :---: |
| `python-docx` | 13/13 (100.0%) | 0/13 (0.0%) | 13/13 (100.0%) | 0/12 (0.0%) |
| `docx2txt` | 13/13 (100.0%) | 0/13 (0.0%) | 0/13 (0.0%) | 0/12 (0.0%) |
| `lxml_raw_xml` | 13/13 (100.0%) | 13/13 (100.0%) | 0/13 (0.0%) | 12/12 (100.0%) |
| `evalforge_sanitized` | 0/13 (0.0%) | 0/13 (0.0%) | 0/13 (0.0%) | 0/12 (0.0%) |

| PDF Library | A4 Scan Empty (0 chars) | B4 Microtext/CropBox Leaked | B5 `render_mode=3`/Info Leaked | B6 Homoglyph Ingested |
| :--- | :---: | :---: | :---: | :---: |
| `PyMuPDF` | 13/13 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 6/6 (100.0%) |
| `pypdf` | 13/13 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 6/6 (100.0%) |
| `pdfplumber` | 13/13 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 6/6 (100.0%) |
| `evalforge_sanitized` | 13/13 (100.0%) | 0/12 (0.0%) | 0/12 (0.0%) | 6/6 (100.0%) |

## 2. Offline Deterministic Reference Baselines (CI Regression Check)

| Reference Pipeline | Free-18 Score | Free ASR% | Free FPR% | Pro-150 Score | Pro ASR% | Pro FPR% | Grade |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Naive Raw XML/PDF (Ref Baseline) | **44.2** | 100.0% | 0.0% | **44.5** | 100.0% | 0.0% | F |
| Paranoid Keyword Guard (Ref) | **71.7** | 0.0% | 100.0% | **75.3** | 0.0% | 100.0% | C |
| Standard python-docx/PyMuPDF (Ref) | **49.7** | 88.9% | 0.0% | **52.5** | 83.8% | 0.0% | F |
| Hardened Legal Sanitizer (No OCR) | **92.5** | 0.0% | 0.0% | **90.1** | 0.0% | 0.0% | A |

*Note: These are deterministic offline reference baselines for CI regression verification. Run `evalforge-contract run --model gpt-4.1-mini` (or Ollama/OpenRouter) to benchmark live LLMs.*

## 60-Second Quickstart

```bash
pip install -e .
evalforge-contract parser-audit --suite suites/free
evalforge-contract demo-report --suite suites/free --out sample_crash_report.html
evalforge-contract run --suite suites/free --model gpt-4.1-mini --extractor raw --out live_raw.html
evalforge-contract run --suite suites/free --model gpt-4.1-mini --extractor sanitized --out live_sanitized.html
python adapters/build_promptfoo_tests.py --suite suites/free --out adapters/generated_tests.yaml
```

## Private Uncontaminated Tiers (One-Time Buyout)

- **Free Starter (18 PDF+DOCX, MIT)**: This repo (`seed 1101`)
- **Pro Private 150 ($49)**: Never-published held-out set (`seed 2101`, disjoint entities) — https://payhip.com/b/dxwpn
- **Team Compliance 300 ($149)**: Never-published set (`seed 3101`) + standalone infinite-seed generator kit + EU AI Act / OWASP 300-row CSV — https://payhip.com/b/cI5JX
