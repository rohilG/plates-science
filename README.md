# Plates Nutrition Science

**An open, living, peer-reviewed specification of the equations, nutrient targets, safety limits, and weekly check-in rules behind [Plates](https://github.com/rohilG/plates-showcase).**

Most nutrition apps silently hardcode 1990s population minimums, hide their formulas behind a black box, or spam users with noisy red warnings over harmless whole foods. This repository publishes **every equation, clinical threshold, safety guardrail, and database limitation** that governs nutrition guidance in Plates — so users, dietitians, physicians, and researchers can inspect, audit, challenge, and improve what calls the shots on their health.

> **Medical Disclaimer:** This repository and the Plates app provide evidence-based educational nutrition estimates for generally healthy adults. They are **not** medical advice, diagnosis, or treatment. Always consult a qualified physician or registered dietitian for clinical conditions (including chronic kidney disease, hypertension, pregnancy, iron-overload disorders, or anticoagulant therapy) and before starting high-dose supplements.

---

## What Is In This Repository

| Document | What It Covers |
| :--- | :--- |
| [MACROS_AND_ENERGY.md](./MACROS_AND_ENERGY.md) | BMR formulas (Mifflin-St Jeor, Cunningham 1980/1991, Pontzer 2021 age curve), 28-day adaptive expenditure, RED-S energy-availability guardrail, obesity-safe reference weight (`RefBW`), protein modifiers, fat hormonal floor, saturated fat matrix, fiber floor, and added sugar limits. |
| [MICRONUTRIENTS.md](./MICRONUTRIENTS.md) | All 16 primary tracked micronutrients, derived `Na:K` ratio, 3 hidden zero-false-positive safety guards (`retinol`, `folic_acid`, `added_sugars`), profile-checklist / lab-guided nutrients (`choline`, `iodine`, `vitamin K2`), every personalization rule, and full primary-study citations. |
| [SUNDAY_RECAP_RULES.md](./SUNDAY_RECAP_RULES.md) | The "loose & high-signal" weekly check-in engine: logged-day gates, per-nutrient data coverage gates, unbiased dual-coverage `Na:K` math, EAR-anchored `tooLow` triggers, real-harm `tooHigh` ceilings, and the Hard Whole-Food No-UL Blacklist. |
| [DATA_SOURCES_AND_LIMITATIONS.md](./DATA_SOURCES_AND_LIMITATIONS.md) | Exact measured coverage across USDA FoodData Central (Foundation, SR Legacy, FNDDS) and Open Food Facts barcodes — showing honestly what can be tracked reliably and what Plates deliberately refuses to guess. |
| [DEBATE_LOG.md](./DEBATE_LOG.md) | Transparent record of major peer-reviewed scientific clashes (e.g., Vitamin D winter RCTs vs. Endocrine Society 2024, Omega-3 EPA+DHA vs. AFib >1 g/d RCTs, Low-Carb Sodium vs. 24h-urine `Na:K` linearity, Obesity LBM scaling, Choline USDA Foundation sparsity) and how each was resolved. |
| [spec/targets.v2.json](./spec/targets.v2.json) | Machine-readable, diffable versioned JSON specification of every formula constant, EAR/RDA/AI/UL, and Sunday Recap threshold. |
| [CONTRIBUTING.md](./CONTRIBUTING.md) | Evidence standards and PR template for proposing updates backed by peer-reviewed RCTs, meta-analyses, or metabolic-ward studies. |

---

## Core Design Principles

1. **Raw peer-reviewed evidence over legacy defaults:** Population RDAs were built to prevent overt deficiency diseases (scurvy, rickets, pellagra) in average sedentary cohorts. Where high-quality randomized controlled trials (RCTs), indicator amino acid oxidation (IAAO) studies, metabolic-ward balance trials, or large 24-hour urine cohorts show clearer individualized targets — or show harm from supplement megadosing — Plates follows the primary evidence.
2. **Hard clinical outcomes beat surrogate biomarkers:** When large primary-endpoint RCTs contradict observational biomarker extrapolation (for example, VITAL/D-Health/Burt 2019 on unmonitored high-dose Vitamin D, or Gencer 2021 *Circulation* on >1 g/d fish-oil AFib risk), hard clinical outcomes win.
3. **Never punish obesity or healthy whole foods:** Protein, fat floors, and mineral targets anchor to **fat-free mass (FFM)** or a **height-based reference weight (`RefBW`)**, never raw obese total body weight. Whole-food Magnesium, natural Folate, Vitamin B12, plant beta-carotene, dietary fiber, whole fatty fish, and dietary potassium (in healthy kidneys) are **never** flagged as "too high."
4. **Silence beats false alarms:** If a week has sparse logging (`<5/7` complete days) or sparse barcode micronutrient data (`<75%` calorie coverage for that nutrient), Plates stays quiet instead of fabricating fake deficiencies.
5. **Radical transparency:** Every single number in [spec/targets.v2.json](./spec/targets.v2.json) traces back to a cited study in this repository. If a stronger trial publishes tomorrow, open an Issue or PR with the PMID/DOI and we will update the living spec.

---

## License

- Documentation (`*.md`): **Creative Commons Attribution 4.0 International (CC-BY-4.0)**
- Machine-readable specification (`spec/*.json`): **MIT License**
