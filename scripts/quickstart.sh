#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="221"
SKILL_SLUG="dat-monte-carlo-risk-simulation"
REPO_URL="https://github.com/vbc-official/dat-monte-carlo-risk-simulation.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Model Equation" "Formula linking uncertain input variables to the target KPI (revenue, cost, duration)."
  printf '  - %s: %s\n' "Input Distributions" "Min/most-likely/max or mean/std for each uncertain driver."
  printf '  - %s: %s\n' "Correlations (Optional)" "Known positive or negative relationships between input drivers."
  printf '  - %s: %s\n' "Simulation Count & Seed" "Number of trials (typically 10,000+) and random seed for reproducibility."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Reproducible Python (NumPy) simulation script with fixed random seed."
  printf '%s\n' "2. [ ] Input distribution table documenting parameters and assumptions."
  printf '%s\n' "3. [ ] Output summary (P10, P50, Mean, P90, and probability of meeting plan/target)."
  printf '%s\n' "4. [ ] Sensitivity ranking (top drivers of outcome variance)."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
