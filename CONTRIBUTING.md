# Contributing to Plates Nutrition Science

Anyone — users, registered dietitians, physicians, exercise physiologists, or data scientists — is welcome to challenge, refine, or update any formula, target, or safety rule in this repository.

## Evidence Bar

To keep Plates grounded in high-signal science (and free of supplement-industry hype or outdated dogma), pull requests should follow this hierarchy of evidence:

1. **Tier A (Strongest):** Large randomized controlled trials (RCTs) with hard clinical endpoints, systematic reviews/meta-analyses of RCTs, doubly labeled water / metabolic-ward balance trials, IAAO studies, or major updated clinical practice guidelines (e.g., Endocrine Society 2024, NASEM, EFSA 2023, KDIGO, Cochrane).
2. **Tier B (Supporting / Context-Specific):** Controlled physiological/performance trials, multi-measurement 24-hour urine prospective cohorts, or robust dose-response meta-analyses.
3. **Generally Insufficient Alone:** Single spot-urine observational studies, mechanistic animal/in-vitro hypotheses without human confirmation, or surrogate biomarker extrapolations contradicted by hard-endpoint human RCTs.

## How to Propose a Change

1. Open an **Issue** or **Pull Request** clearly stating:
   - **What number or rule should change** (reference both the relevant `.md` file and `spec/targets.v2.json`).
   - **Primary citations** (Author, Year, Journal, **PMID or DOI**, sample size, and primary outcome).
   - **Population scope & edge cases** (does this apply to everyone, or only a specific subgroup such as pregnancy, older adults ≥60, endurance athletes, or CKD/HTN?).
   - **False-positive risk** (could this change trigger noisy or harmful alerts given USDA / Open Food Facts barcode sparsity?).
2. All accepted updates are versioned in `spec/` and documented in `DEBATE_LOG.md` so users can see exactly what changed and why.
