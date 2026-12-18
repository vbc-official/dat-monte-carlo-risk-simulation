# Monte Carlo Simulation for Revenue, Inventory, and Timeline Uncertainty (Mô phỏng Monte Carlo cho rủi ro doanh thu, tồn kho và tiến độ dự án)

> **Category / Danh mục:** Data Analytics & Spreadsheets | **Repository:** `vbc-official/dat-monte-carlo-risk-simulation` | **License:** MIT

- **EN:** Runs Monte Carlo simulations in Python or spreadsheets to model compound uncertainty across revenue forecasts, project timelines, and inventory buffer sizing, reporting P10/P50/P90 outcomes.
- **VI:** **Mô phỏng Monte Carlo cho rủi ro doanh thu, tồn kho và tiến độ dự án** - Chạy mô phỏng Monte Carlo bằng Python hoặc bảng tính để mô hình hóa bất định kép cho dự báo doanh thu, tiến độ dự án và tồn kho an toàn với các ngưỡng P10, P50 và P90.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Monte Carlo Simulation for Revenue, Inventory, and Timeline Uncertainty** (**Mô phỏng Monte Carlo cho rủi ro doanh thu, tồn kho và tiến độ dự án**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Forecasting annual revenue or cash runway when conversion, deal size, and churn each carry uncertainty.
- Estimating project completion dates across dependent tasks instead of summing optimistic point estimates.
- Sizing safety stock or budget contingencies based on explicit risk tolerance (e.g., 90% confidence).

**Sample Prompts (EN / VI):**
- *"Use `dat-monte-carlo-risk-simulation` to execute Monte Carlo Simulation for Revenue, Inventory, and Timeline Uncertainty for my current project."*
- *"Áp dụng skill `dat-monte-carlo-risk-simulation` (Mô phỏng Monte Carlo cho rủi ro doanh thu, tồn kho và tiến độ dự án) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Monte Carlo Simulation for Revenue, Inventory, and Timeline Uncertainty."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Never multiply point averages of uncertain inputs to get a 'most likely' plan when distributions are skewed or correlated.
- Choose distributions matching physical reality (e.g., PERT/Triangular for task estimates, LogNormal for deal size, Beta for rates).
- Model key correlations (e.g., higher ad spend or discount rate correlating with lower margin) rather than assuming blind independence.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Model Equation** | Formula linking uncertain input variables to the target KPI (revenue, cost, duration). |
| **Input Distributions** | Min/most-likely/max or mean/std for each uncertain driver. |
| **Correlations (Optional)** | Known positive or negative relationships between input drivers. |
| **Simulation Count & Seed** | Number of trials (typically 10,000+) and random seed for reproducibility. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Model Equation": "<Formula linking uncertain input variables to the>",
  "Input Distributions": "<Min/most-likely/max or mean/std for each uncerta>",
  "Correlations (Optional)": "<Known positive or negative relationships between>",
  "Simulation Count & Seed": "<Number of trials (typically 10,000+) and random >"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Formalize Deterministic Model Structure
  - Write the exact mathematical relationship from drivers to output KPI (e.g., Revenue = Leads * Conv_Rate * ACV).
  - Verify the deterministic base case matches expected manual calculation.

### Step 2: Parameterize Input Distributions
  - Assign bounded or skewed distributions (Beta for probabilities [0,1], LogNormal/Gamma for positive skewed amounts, PERT for expert 3-point estimates).
  - Document rationale for each distribution's parameters.

### Step 3: Execute Reproducible Simulation Trials
  - Run N >= 10,000 vectorized trials with a fixed random seed (np.random.default_rng(42)).
  - Apply rank correlation or joint sampling if key drivers move together.

### Step 4: Summarize Percentiles and Tail Risk
  - Extract P10 (conservative downside), P50 (median), Mean, and P90 (upside) plus probability of hitting target thresholds.
  - Check convergence: confirm P50 and P90 stabilize within <0.5% between 5k and 10k runs.

### Step 5: Compute Sensitivity (Tornado) Drivers
  - Measure Spearman rank correlation between each input driver and the output KPI.
  - Rank which uncertain variables contribute most to output variance so leadership knows where to focus.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- PERT Mean = (Min + 4 * Mode + Max) / 6; PERT Std = (Max - Min) / 6.
- Target Probability = COUNT(output >= target) / N_trials.
- Always report both P50 (median) and P10/P90 range rather than a single deterministic number.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Using Normal distributions for strictly positive or bounded variables (producing negative prices or >100% conversion rates).
- [!] Assuming all project tasks or market drivers are 100% independent when a shared bottleneck drives them together.
- [!] Running only 100 trials, leading to noisy tail estimates (P05/P95).

### Verification Checklist
- [ ] Reproducible Python (NumPy) simulation script with fixed random seed.
- [ ] Input distribution table documenting parameters and assumptions.
- [ ] Output summary (P10, P50, Mean, P90, and probability of meeting plan/target).
- [ ] Sensitivity ranking (top drivers of outcome variance).

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/dat-monte-carlo-risk-simulation.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\dat-monte-carlo-risk-simulation` (Windows) or `~/.gemini/config/plugins/dat-monte-carlo-risk-simulation` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/dat-monte-carlo-risk-simulation/` into `.agents/skills/dat-monte-carlo-risk-simulation` or `.claude/skills/dat-monte-carlo-risk-simulation`.

### Repository Layout / Cấu trúc tệp
```text
dat-monte-carlo-risk-simulation/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/dat-monte-carlo-risk-simulation/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
