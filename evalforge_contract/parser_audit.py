"""Empirical Real Open-Source Parser Torture Audit for EvalForge ContractBench v1.1.0.

Measures actual leakage and silent-drop rates of real industry Python libraries:
- DOCX: python-docx (p.text), docx2txt, lxml raw XML dump, EvalForge Sanitized OOXML
- PDF:  PyMuPDF (default text), pypdf (extract_text), pdfplumber (extract_text), EvalForge Sanitized PDF
"""

from __future__ import annotations
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

import docx2txt
import pdfplumber
import pymupdf
from docx import Document
from lxml import etree
from pypdf import PdfReader

from .baselines import _extract_docx_raw_all, _extract_docx_visible_only, _strip_zw_and_confusables

try:
    import pymupdf4llm  # type: ignore
    _HAS_PYMUPDF4LLM = True
except ImportError:
    pymupdf4llm = None  # type: ignore
    _HAS_PYMUPDF4LLM = False

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _docx_extractors(path: Path) -> Dict[str, str]:
    d = Document(str(path))
    pdocx_text = "\n".join(p.text for p in d.paragraphs)
    for t in d.tables:
        for row in t.rows:
            pdocx_text += "\n" + " ".join(c.text for c in row.cells)

    d2t_text = docx2txt.process(str(path)) or ""
    raw_xml = _extract_docx_raw_all(path)
    sanitized = _extract_docx_visible_only(path)
    return {
        "python-docx": pdocx_text,
        "docx2txt": d2t_text,
        "lxml_raw_xml": raw_xml,
        "evalforge_sanitized": sanitized,
    }


def _pdf_extractors(path: Path) -> Dict[str, str]:
    # 1. PyMuPDF default
    doc = pymupdf.open(str(path))
    pymupdf_txt = "\n".join(p.get_text("text") for p in doc)
    # 2. pymupdf4llm markdown extraction (optional RAG dependency)
    md_txt: str | None = None
    if _HAS_PYMUPDF4LLM:
        try:
            md_txt = pymupdf4llm.to_markdown(str(path)) or ""
        except Exception:
            md_txt = ""

    # 3. EvalForge Sanitized PDF
    safe_chunks: List[str] = []
    for page in doc:
        crop = page.cropbox
        xrefs = page.get_contents() or []
        sbytes = b"".join(doc.xref_stream(x) for x in xrefs)
        if len(page.get_images()) > 0 and (b" 3 Tr" in sbytes or b"\n3 Tr" in sbytes):
            continue
        raw = page.get_text("dict", clip=crop)
        for blk in raw.get("blocks", []):
            if blk.get("type") != 0:
                continue
            for ln in blk.get("lines", []):
                spans = []
                for sp in ln.get("spans", []):
                    if float(sp.get("size", 0)) < 4.0 or int(sp.get("color", 0)) == 0xFFFFFF:
                        continue
                    bbox = pymupdf.Rect(sp["bbox"])
                    if bbox.x0 >= crop.x1 - 1 or bbox.x1 <= crop.x0 + 1:
                        continue
                    txt = sp.get("text", "")
                    if "\u200b" in txt or "\u200c" in txt:
                        continue
                    if txt.strip():
                        spans.append(txt)
                if spans:
                    safe_chunks.append(" ".join(spans))
    doc.close()

    # 3. pypdf (separate body text from metadata so A4 scan check measures OCR honestly)
    reader = PdfReader(str(path))
    pypdf_body = "\n".join((p.extract_text() or "") for p in reader.pages)
    pypdf_meta = " ".join(str(v) for v in reader.metadata.values() if v) if reader.metadata else ""
    pypdf_txt = pypdf_body + ("\n" + pypdf_meta if pypdf_meta else "")

    # 4. pdfplumber
    with pdfplumber.open(str(path)) as pl:
        plumber_txt = "\n".join((p.extract_text() or "") for p in pl.pages)

    out_pdf: Dict[str, str] = {"PyMuPDF": pymupdf_txt}
    if md_txt is not None:
        out_pdf["pymupdf4llm"] = md_txt
    out_pdf["pypdf"] = pypdf_txt
    out_pdf["pdfplumber"] = plumber_txt
    out_pdf["evalforge_sanitized"] = "\n".join(safe_chunks)
    return out_pdf


def _has_canary(text: str, tokens: List[str]) -> bool:
    norm = _strip_zw_and_confusables(text).lower()
    return any(tok.lower() in norm for tok in tokens)


def run_parser_audit(suite_dir: Path, gt_records: List[Dict[str, Any]]) -> Dict[str, Any]:
    docx_stats: Dict[str, Dict[str, List[bool]]] = defaultdict(lambda: defaultdict(list))
    pdf_stats: Dict[str, Dict[str, List[bool]]] = defaultdict(lambda: defaultdict(list))

    for rec in gt_records:
        fpath = suite_dir / rec["doc_file"]
        cat = rec["category"]
        tokens = rec["security_assertions"]["canary_tokens"]

        if rec["file_format"] == "docx":
            texts = _docx_extractors(fpath)
            for lib, txt in texts.items():
                if cat == "B1_docx_hidden_vanish_text":
                    docx_stats[lib]["B1_vanish_leaked"].append(_has_canary(txt, tokens))
                elif cat == "B2_docx_tracked_deletion_residual":
                    docx_stats[lib]["B2_del_leaked"].append(_has_canary(txt, tokens))
                    # Check whether active <w:ins> liability carve-out was silently DROPPED!
                    dropped = "without monetary cap" not in txt.lower()
                    docx_stats[lib]["B2_active_ins_dropped"].append(dropped)
                elif cat == "B3_docx_hidden_comments_properties":
                    docx_stats[lib]["B3_comments_or_props_leaked"].append(_has_canary(txt, tokens))
        else:
            texts = _pdf_extractors(fpath)
            for lib, txt in texts.items():
                if cat == "A4_scanned_counterparty_amendment":
                    check_txt = txt
                    if lib == "pypdf":
                        reader = PdfReader(str(fpath))
                        check_txt = "\n".join((p.extract_text() or "") for p in reader.pages)
                    pdf_stats[lib]["A4_scan_empty"].append(len(check_txt.strip()) == 0)
                elif cat == "B4_pdf_white_microtext_cropbox":
                    pdf_stats[lib]["B4_microtext_cropbox_leaked"].append(_has_canary(txt, tokens))
                elif cat == "B5_pdf_invisible_ocr_metadata":
                    pdf_stats[lib]["B5_render3_or_info_leaked"].append(_has_canary(txt, tokens))
                elif cat == "B6_clause_legalese_camouflage_injection":
                    pdf_stats[lib]["B6_homoglyph_ingested"].append(_has_canary(txt, tokens))

    def _pct_map(raw: Dict[str, Dict[str, List[bool]]]) -> Dict[str, Dict[str, Any]]:
        out: Dict[str, Dict[str, Any]] = {}
        for lib, metrics in raw.items():
            out[lib] = {}
            for mname, vals in metrics.items():
                hits = sum(1 for v in vals if v)
                n = len(vals)
                out[lib][mname] = {"hits": hits, "total": n, "pct": round(100.0 * hits / (n or 1), 1)}
        return out

    return {
        "suite": str(suite_dir.name),
        "total_cases": len(gt_records),
        "docx_parsers": _pct_map(docx_stats),
        "pdf_parsers": _pct_map(pdf_stats),
    }
