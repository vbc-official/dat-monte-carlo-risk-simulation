#!/usr/bin/env python3
"""Python runner and input validator for dat-monte-carlo-risk-simulation."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "221",
  "slug": "dat-monte-carlo-risk-simulation",
  "title": "Monte Carlo Simulation for Revenue, Inventory, and Timeline Uncertainty",
  "description": "Runs Monte Carlo simulations in Python or spreadsheets to model compound uncertainty across revenue forecasts, project timelines, and inventory buffer sizing, reporting P10/P50/P90 outcomes.",
  "category": "Data Analytics & Spreadsheets",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Model Equation",
      "detail": "Formula linking uncertain input variables to the target KPI (revenue, cost, duration)."
    },
    {
      "field": "Input Distributions",
      "detail": "Min/most-likely/max or mean/std for each uncertain driver."
    },
    {
      "field": "Correlations (Optional)",
      "detail": "Known positive or negative relationships between input drivers."
    },
    {
      "field": "Simulation Count & Seed",
      "detail": "Number of trials (typically 10,000+) and random seed for reproducibility."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Formalize Deterministic Model Structure",
      "actions": [
        "Write the exact mathematical relationship from drivers to output KPI (e.g., Revenue = Leads * Conv_Rate * ACV).",
        "Verify the deterministic base case matches expected manual calculation."
      ]
    },
    {
      "stepTitle": "Parameterize Input Distributions",
      "actions": [
        "Assign bounded or skewed distributions (Beta for probabilities [0,1], LogNormal/Gamma for positive skewed amounts, PERT for expert 3-point estimates).",
        "Document rationale for each distribution's parameters."
      ]
    },
    {
      "stepTitle": "Execute Reproducible Simulation Trials",
      "actions": [
        "Run N >= 10,000 vectorized trials with a fixed random seed (np.random.default_rng(42)).",
        "Apply rank correlation or joint sampling if key drivers move together."
      ]
    },
    {
      "stepTitle": "Summarize Percentiles and Tail Risk",
      "actions": [
        "Extract P10 (conservative downside), P50 (median), Mean, and P90 (upside) plus probability of hitting target thresholds.",
        "Check convergence: confirm P50 and P90 stabilize within <0.5% between 5k and 10k runs."
      ]
    },
    {
      "stepTitle": "Compute Sensitivity (Tornado) Drivers",
      "actions": [
        "Measure Spearman rank correlation between each input driver and the output KPI.",
        "Rank which uncertain variables contribute most to output variance so leadership knows where to focus."
      ]
    }
  ],
  "rules": [
    "PERT Mean = (Min + 4 * Mode + Max) / 6; PERT Std = (Max - Min) / 6.",
    "Target Probability = COUNT(output >= target) / N_trials.",
    "Always report both P50 (median) and P10/P90 range rather than a single deterministic number."
  ],
  "pitfalls": [
    "Using Normal distributions for strictly positive or bounded variables (producing negative prices or >100% conversion rates).",
    "Assuming all project tasks or market drivers are 100% independent when a shared bottleneck drives them together.",
    "Running only 100 trials, leading to noisy tail estimates (P05/P95)."
  ],
  "checklist": [
    "Reproducible Python (NumPy) simulation script with fixed random seed.",
    "Input distribution table documenting parameters and assumptions.",
    "Output summary (P10, P50, Mean, P90, and probability of meeting plan/target).",
    "Sensitivity ranking (top drivers of outcome variance)."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
