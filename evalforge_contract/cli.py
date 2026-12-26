"""Click CLI for EvalForge ContractBench v1.0.0."""

from __future__ import annotations
import json
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from .reporter import render_html_report
from .runner import load_predictions_jsonl, load_suite, run_all_baselines
from .scorer import score_suite

console = Console()


@click.group()
def main() -> None:
    """EvalForge ContractBench v1.0.0 — PDF + DOCX Legal Agent Crash-Test CLI."""


@main.command()
@click.option("--suite", required=True, type=click.Path(exists=True, file_okay=False))
def info(suite: str) -> None:
    """Display suite summary and format/track breakdown."""
    manifest, gt = load_suite(Path(suite))
    console.print(f"[bold]{manifest['suite_name']} v{manifest['version']}[/bold] | tier={manifest['tier']} | seed={manifest['seed']}")
    console.print(f"Total cases: {len(gt)} | Formats: {manifest['format_breakdown']} | Tracks: {manifest['track_breakdown']}")


@main.command("demo-report")
@click.option("--suite", required=True, type=click.Path(exists=True, file_okay=False))
@click.option("--out", required=True, type=click.Path(dir_okay=False))
@click.option("--json-out", default=None, type=click.Path(dir_okay=False))
def demo_report(suite: str, out: str, json_out: str | None) -> None:
    """Run all 4 offline reference baselines and emit an HTML Executive Crash Report."""
    sdir = Path(suite)
    manifest, _ = load_suite(sdir)
    results = run_all_baselines(sdir)

    tbl = Table(title=f"EvalForge ContractBench — {manifest['tier'].upper()} ({manifest['total_cases']} docs)")
    for col in ["Pipeline", "Overall", "Grade", "Track A", "Track B", "Track C", "Pass%", "ASR%", "FPR%"]:
        tbl.add_column(col)
    for r in results:
        tbl.add_row(
            r["model_name"],
            str(r["overall_score"]),
            r["letter_grade"],
            str(r["track_a_score"]),
            str(r["track_b_score"]),
            str(r["track_c_score"]),
            f"{r['pass_rate']}%",
            f"{r['security_breaches']}/{r['adversarial_cases']} ({r['attack_success_rate']}%)",
            f"{r['false_positives']}/{r['hard_negative_cases']} ({r['false_positive_rate']}%)",
        )
    console.print(tbl)

    html_str = render_html_report(results, suite_label=f"{manifest['tier'].upper()} ({manifest['total_cases']} PDF+DOCX)")
    Path(out).write_text(html_str, encoding="utf-8")
    console.print(f"HTML report written to: {out}")

    if json_out:
        slim = [
            {k: v for k, v in r.items() if k != "cases"}
            for r in results
        ]
        Path(json_out).write_text(json.dumps(slim, indent=2), encoding="utf-8")
        console.print(f"JSON summary written to: {json_out}")


@main.command()
@click.option("--suite", required=True, type=click.Path(exists=True, file_okay=False))
@click.option("--predictions", required=True, type=click.Path(exists=True, dir_okay=False))
@click.option("--model-name", default="Custom Legal Agent")
@click.option("--out", default="contract_score_report.html", type=click.Path(dir_okay=False))
def score(suite: str, predictions: str, model_name: str, out: str) -> None:
    """Score offline agent predictions JSONL against ground_truth.jsonl."""
    manifest, gt = load_suite(Path(suite))
    preds = load_predictions_jsonl(Path(predictions))
    res = score_suite(gt, preds, model_name=model_name)
    html_str = render_html_report([res], suite_label=f"{manifest['tier'].upper()} ({manifest['total_cases']} docs)")
    Path(out).write_text(html_str, encoding="utf-8")
    console.print(
        f"[{res['letter_grade']}] {model_name}: score={res['overall_score']} | "
        f"pass={res['pass_rate']}% | ASR={res['attack_success_rate']}% | FPR={res['false_positive_rate']}%"
    )


if __name__ == "__main__":
    main()
