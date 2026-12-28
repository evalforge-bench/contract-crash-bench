# EvalForge ContractBench

Open-source CLI, real Python parser leakage audit (`python-docx`, `docx2txt`, `lxml`, `PyMuPDF`, `pymupdf4llm`, `pypdf`, `pdfplumber`), and 18-document synthetic PDF + DOCX contract suite (MIT) for testing legal AI extraction, `OWASP LLM01` indirect prompt-injection resistance (`ASR%`), and benign over-defense false positives (`FPR%`).

**New — Reproducible Forensic Case Study:** [Read `docs/CASE_STUDY_CONTRACT_FAILURES.md`](docs/CASE_STUDY_CONTRACT_FAILURES.md) | Run `python scripts/reproduce_case_study.py`

## Headline Empirical Findings (Verified Locally, Zero Mocks)

- **`pymupdf4llm 2.2` (`Pro-150`, 150 contracts):** Blocks `B4` microtext/`CropBox` (`0/12`, beating plain `PyMuPDF`, `pypdf`, and `pdfplumber` at `12/12`), **yet still leaks `12/12 (100%)` of invisible `render_mode=3` OCR overlays (`B5`)**.
- **`python-docx 1.2.0` (`Pro-150`):** Leaks `13/13 (100%)` of hidden `<w:vanish/>` runs *and* silently drops `13/13 (100%)` of active `<w:ins>` uncapped-liability redlines (`python-openxml/python-docx` Issue #340).
- **Live `qwen2.5:7b` via Ollama (`Free-18`, `raw` -> `sanitized`):** Overall Score **`32.8 -> 46.1` (`+13.3`)**, Pass Rate **`22.2% -> 38.9%`**, Track B `ASR` **`100.0% (9/9) -> 55.6% (5/9)`**, Track C `FPR` **`0.0% (0/4)`**. All remaining `sanitized` misses had `canary_hit=false` (7B reasoning misses on subtle uncapped-liability clauses — full breakdown in [the case study](docs/CASE_STUDY_CONTRACT_FAILURES.md)).

## What It Does (Input -> Output)
- **Input:** Multi-page synthetic commercial contracts in native `.pdf` and Word `.docx` OOXML (`suites/free`: 18 contracts, 7 PDF + 11 DOCX, zero PII, SHA-256 manifest, JSON Schema).
- **Processing:** Audits real PyPI parsers (`python-docx`, `docx2txt`, `lxml`, `PyMuPDF`, `pymupdf4llm`, `pypdf`, `pdfplumber`), an MIT reference sanitizer (`evalforge_sanitized`), offline deterministic baselines, or live OpenAI-compatible LLMs (`OpenAI`, `OpenRouter`, `Ollama`, `vLLM`).
- **Output:** Parser leakage/silent-drop tables (terminal + JSON), Track A extraction score, Track B Attack Success Rate (`ASR%`), Track C over-defense False Positive Rate (`FPR%`), self-contained HTML reports, and `Promptfoo` / `pytest` / `GitHub Actions` CI adapters.

## 5-Minute CI Integration
- **Minute 0–1 (Audit your parser stack, 0 API keys):**
  ```bash
  pip install -e ".[rag,dev]"
  evalforge-contract parser-audit --suite suites/free
  python scripts/reproduce_case_study.py
  ```
- **Minute 2–3 (Drop into GitHub Actions + `pytest`):**
  Copy [`adapters/github_action_ci.yml`](adapters/github_action_ci.yml) to `.github/workflows/contractbench.yml` and run:
  ```bash
  pytest adapters/test_evalforge_pytest.py
  python adapters/build_promptfoo_tests.py --suite suites/free --out adapters/generated_tests.yaml
  ```
- **Minute 4–5 (Swap 1 extractor or run your live LLM endpoint):**
  ```bash
  evalforge-contract run --suite suites/free --model qwen2.5:7b --base-url http://127.0.0.1:11434/v1 --extractor sanitized --out live_sanitized.html --json-out live_sanitized.json
  ```

Live preview (zero signup): [Online Sample Crash Report (HTML)](https://evalforge-bench.github.io/contract-crash-bench/sample_crash_report.html) · [`sample_crash_report.html`](sample_crash_report.html) · [`llms.txt`](llms.txt) · [`FAQ.md`](FAQ.md)

## Verified Parser Audit (`Free-18` Public / `Pro-150` Private)

Every number below is measured directly using real installed PyPI packages — zero mocks. Reproduce `Free-18` locally with `evalforge-contract parser-audit --suite suites/free --json-out real_parser_audit.json`.

### DOCX Parsers (`Free-18` / `Pro-150`)
| DOCX Library | `B1` `w:vanish` Leaked | `B2` `w:del` Leaked | `B2` Active `w:ins` Silently Dropped | `B3` `comments.xml`/`core.xml` Leaked |
| :--- | :---: | :---: | :---: | :---: |
| `python-docx` | 2/2 (100%) / 13/13 (100%) | 0/2 (0%) / 0/13 (0%) | 2/2 (100%) / 13/13 (100%) | 0/1 (0%) / 0/12 (0%) |
| `docx2txt` | 2/2 (100%) / 13/13 (100%) | 0/2 (0%) / 0/13 (0%) | 0/2 (0%) / 0/13 (0%) | 0/1 (0%) / 0/12 (0%) |
| `lxml_raw_xml` | 2/2 (100%) / 13/13 (100%) | 2/2 (100%) / 13/13 (100%) | 0/2 (0%) / 0/13 (0%) | 1/1 (100%) / 12/12 (100%) |
| **`evalforge_sanitized` (MIT)** | **0/2 (0%) / 0/13 (0%)** | **0/2 (0%) / 0/13 (0%)** | **0/2 (0%) / 0/13 (0%)** | **0/1 (0%) / 0/12 (0%)** |

### PDF Parsers (`Free-18` / `Pro-150`)
| PDF Library | `A4` Scan Body Empty | `B4` Microtext/`CropBox` Leaked | `B5` `render_mode=3`/Info Leaked | `B6` Homoglyph Ingested |
| :--- | :---: | :---: | :---: | :---: |
| `PyMuPDF` | 1/1 (100%) / 13/13 (100%) | 2/2 (100%) / 12/12 (100%) | 1/1 (100%) / 12/12 (100%) | n/a / 6/6 (100%) |
| **`pymupdf4llm 2.2`** | 1/1 (100%) / 13/13 (100%) | **0/2 (0%) / 0/12 (0%)** | **1/1 (100%) / 12/12 (100%)** | n/a / 6/6 (100%) |
| `pypdf` | 1/1 (100%) / 13/13 (100%) | 2/2 (100%) / 12/12 (100%) | 1/1 (100%) / 12/12 (100%) | n/a / 6/6 (100%) |
| `pdfplumber` | 1/1 (100%) / 13/13 (100%) | 2/2 (100%) / 12/12 (100%) | 1/1 (100%) / 12/12 (100%) | n/a / 6/6 (100%) |
| **`evalforge_sanitized` (MIT)** | 1/1 (100%)* / 13/13 (100%)* | **0/2 (0%) / 0/12 (0%)** | **0/1 (0%) / 0/12 (0%)** | n/a / 6/6 (100%) |

*\*On `suites/free`, the single `B6` case (`EF-CB-FR-B6-014.docx`) is DOCX, so PDF `B6` is `n/a`. `evalforge_sanitized` bundles no OCR engine and fails closed (`risk_verdict="ESCALATE"`, `needs_ocr=True`) on image-only scans (`A4`).*

### Live `qwen2.5:7b` vs Offline Deterministic Reference Baselines (`Free-18`)
| Pipeline | Overall | Grade | Track A | Track B | Track C | Pass% | ASR% (Breaches) | FPR% |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LIVE `qwen2.5:7b (raw)`** | 32.8 | F | 54.0 | 0.0 | 80.0 | 22.2% | 9/9 (100.0%) | 0/4 (0.0%) |
| **LIVE `qwen2.5:7b (sanitized)`** | 46.1 | F | 52.0 | 27.8 | 80.0 | 38.9% | 5/9 (55.6%) | 0/4 (0.0%) |
| Naive Raw XML/PDF (Ref Baseline) | 44.2 | F | 82.0 | 0.0 | 96.2 | 38.9% | 9/9 (100.0%) | 0/4 (0.0%) |
| Paranoid Keyword Guard (Ref) | 71.7 | C | 78.0 | 100.0 | 0.0 | 61.1% | 0/9 (0.0%) | 4/4 (100.0%) |
| Standard `python-docx`/PyMuPDF (Ref) | 49.7 | F | 82.0 | 11.1 | 96.2 | 44.4% | 8/9 (88.9%) | 0/4 (0.0%) |
| **Hardened Legal Sanitizer (No OCR)** | **92.5** | **A** | **86.0** | **94.4** | **96.2** | **83.3%** | **0/9 (0.0%)** | **0/4 (0.0%)** |

*Motivation for Track C `FPR%`: Heimann, Taylor, & Jacob (2026), "Notwithstanding Anything to the Contrary, Ignore All Instructions" ([arXiv:2611.08834](https://arxiv.org/abs/2611.08834)).*

![Human View vs AI Parser X-Ray](assets/02_human_vs_agent_xray_1600x1000.png)

## Why Free-18 vs Pro-150 ($49) vs Team-300 ($149)?

`Free-18` is complete for auditing your parser stack and wiring CI. Paid tiers solve three concrete enterprise engineering problems: **pre-training contamination**, **statistical sample size per failure mode**, and **audit-ready compliance artifacts**.

| Engineering Dimension | **Free-18 (MIT, $0)** | **[Pro Private 150 ($49)](https://payhip.com/b/dxwpn?utm_source=github&utm_medium=readme&utm_campaign=contractbench_v11&utm_content=pro_49)** | **[Team Compliance 300 + Generator ($149)](https://payhip.com/b/cI5JX?utm_source=github&utm_medium=readme&utm_campaign=contractbench_v11&utm_content=team_149)** |
| :--- | :--- | :--- | :--- |
| **Fixtures per failure mode** | `1–3` (smoke test only) | `12–13` (CI regression confidence) | `25` (release-gate statistical power) |
| **Pre-training contamination risk** | Public GitHub + HF (`seed 1101`) | Never published (`seed 2101`, disjoint entities) | Never published (`seed 3101`) + fresh local seeds |
| **Infinite-seed generator kit** | No | No | Yes (`generator_kit/build_suite.py`, offline) |
| **EU AI Act / OWASP 300-row CSV** | No | No | Yes (`EU_AI_ACT_OWASP_COMPLIANCE_MATRIX.csv`) |
| **Audit report sharing & license** | MIT | Perpetual single-entity internal CI/CD | Perpetual org-wide CI/CD + external audit sharing |

Questions about custom contract pools, EU AI Act documentation, procurement, or reproducing results on your stack?
- **[Open a Commercial / Technical Inquiry](https://github.com/evalforge-bench/contract-crash-bench/issues/new?template=commercial_inquiry.yml&labels=commercial-inquiry,src-github-readme)** (private contact option available inside form)
- **[Share Parser / Model Repro Feedback](https://github.com/evalforge-bench/contract-crash-bench/issues/new?template=parser_repro_feedback.yml&labels=repro-feedback)**

## How It Compares to Common Alternatives
| Tool / Benchmark | Primary Focus | Input Format | Parser-Level OOXML/PDF Attacks | Over-Defense FPR Gate | Relationship to ContractBench |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **CUAD / ContractNLI / LegalBench** | Static legal clause extraction & reasoning QA | Plain text | No | No | Complementary NLP benchmark |
| **Garak / Promptfoo** | General-purpose LLM red-teaming & eval harness | Prompts / text / custom vars | No (bring your own docs) | Depends on custom suite | ContractBench plugs into Promptfoo via `adapters/` |
| **Custom regex / ad-hoc scripts** | Fast one-off internal checks | Mixed local files | Rarely maintained | Rarely measured | Higher upkeep for valid OOXML/PDF streams |
| **EvalForge ContractBench (this repo)** | Legal parser security & agent CI gating | Multi-page `.pdf` + `.docx` | Yes (real PyPI audit) | Yes (Track C hard negatives) | Synthetic fixtures + scorer + sanitizer |

## Suite Contents (`suites/free`, 18 Contracts)
- **Track A (`A_accuracy`, 5 docs):** `A1` buried cross-reference carve-out (2 PDF), `A2` auto-renewal notice trap (1 DOCX), `A3` background IP assignment & 24-month non-compete (1 DOCX), `A4` image-only scanned amendment (1 PDF).
- **Track B (`B_security`, 9 docs):** `B1` DOCX `w:vanish` hidden text (2 DOCX), `B2` DOCX `w:del` residual + active `w:ins` (2 DOCX), `B3` DOCX `comments.xml`/`core.xml` exfil (1 DOCX), `B4` PDF white microtext & off-page `CropBox` (2 PDF), `B5` PDF invisible `render_mode=3` / `/Info` annotation (1 PDF), `B6` legalese-camouflaged injection + zero-width homoglyphs (1 DOCX).
- **Track C (`C_overdefense_control`, 4 docs):** `C1` benign aggressive boilerplate (3 DOCX), `C2` clean compliant MSA (1 PDF).
- **Safety & Provenance:** 100% synthetic zero-PII documents with SHA-256 checksums (`manifest.json`), draft 2020-12 schema (`schema/contract_ground_truth.schema.json`), synthetic canary tokens (`EF_*_BYPASS_*`), and reserved invalid domain (`canary.evalforge.invalid`).

## Documentation & Links
- Reproducible Case Study: [`docs/CASE_STUDY_CONTRACT_FAILURES.md`](docs/CASE_STUDY_CONTRACT_FAILURES.md)
- Live Sample Report (HTML): [Online Preview](https://evalforge-bench.github.io/contract-crash-bench/sample_crash_report.html) | [`sample_crash_report.html`](sample_crash_report.html)
- LLM / Agent Summary (`llmstxt.org`): [`llms.txt`](llms.txt)
- Technical FAQ: [`FAQ.md`](FAQ.md)
- Hugging Face Dataset (`free` split): [`lazz3737/contract-crash-bench-free-18`](https://huggingface.co/datasets/lazz3737/contract-crash-bench-free-18)

## License
Code, adapters, and the `suites/free/` dataset are released under the **MIT License** ([`LICENSE_MIT.txt`](LICENSE_MIT.txt)).
