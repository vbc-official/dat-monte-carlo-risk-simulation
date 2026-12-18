import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
