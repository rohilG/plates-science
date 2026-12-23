# Scientific Debate Log (How Clashes Were Resolved)

Nutrition science is full of genuine tensions between **sports-physiology / biomarker optimization literature** and **clinical-epidemiology / hard-outcome randomized controlled trials (RCTs)**. Before locking the Plates v2 specification, we ran a structured multi-round adversarial review pitting both perspectives against hard USDA database measurements.

Below is the transparent record of every major disagreement and why we landed where we did.

---

## Debate 1: Vitamin D — Winter Sufficiency RCTs vs. VITAL / Endocrine Society 2024
- **Performance / Biomarker Argument:** Cashman et al. (2017, *Nutrients*, N = 882 winter IPD meta-analysis) showed `26 mcg/d (1,040 IU)` is needed to keep 97.5% of adults `≥ 50 nmol/L` with zero UVB; Tobias et al. (2023, *JAMA Netw Open*) showed BMI ≥ 30 blunts serum 25(OH)D response. Should Plates auto-escalate daily targets to `25–75 mcg` for low sun, dark skin, or high BMI?
- **Clinical RCT Counterargument:** Large primary-endpoint trials — **VITAL** (Manson 2019 *NEJM*), **VITAL Fractures** (LeBoff 2022 *NEJM*, HR 0.98), **D-Health** (Neale 2022 *Lancet DE*, HR 1.04), and **ViDA** (Scragg 2017, HR 1.02) — showed no hard-outcome benefit from empiric high-dose supplementation in generally replete adults 19–74. Worse, **Burt et al. (2019, *JAMA*)** showed *greater* radial bone mineral density loss at 4,000 IU (`−2.4%`) and 10,000 IU (`−3.5%`) vs 400 IU (`−1.2%`), and **Sanders et al. (2010, *JAMA*)** showed increased falls (`RR 1.15`) on annual boluses. **Endocrine Society 2024 (Demay et al., *JCEM*)** recommends against routine empiric >DRI dosing in healthy adults 19–74.
- **Resolution:** Keep daily numeric targets at **`15 mcg (600 IU)`** (`19–70y`) and **`20 mcg (800 IU)`** (`≥71y`). For low-sun / winter / darker skin / BMI ≥ 30, surface a calm clinician note referencing winter `20–25 mcg` sufficiency kinetics without blindly pushing 50–75 mcg. Add a soft caution `> 50 mcg/d` sustained without labs, hard UL `100 mcg/d`, and explicit Endocrine Society 2024 guidance for pregnancy, high-risk prediabetes, and adults `≥ 75y`.

---

## Debate 2: Omega-3 EPA + DHA — Omega-3 Index Optimization vs. AFib RCT Harm
- **Performance Argument:** Reaching an Omega-3 Index `≥ 8%` (Harris & von Schacky 2004; McBurney 2021 *AJCN*) often takes `1,000–2,000 mg/d` combined EPA+DHA.
- **Clinical RCT Counterargument:** **VITAL** (MACE HR 0.92) and **STRENGTH** (Nicholls 2020 *JAMA*, 4 g/d EPA/DHA HR 0.99 futility) failed to confirm cardiovascular benefit in general/mixed populations, while **Gencer et al. (2021, *Circulation*, 7 RCTs)** demonstrated a clear dose-dependent increase in **atrial fibrillation**: overall **HR 1.25**, jumping to **HR 1.49 at `> 1 g/d`** vs HR 1.12 at `≤ 1 g/d`.
- **Resolution:** Set a **food-first target of `250–500 mg/d` EPA+DHA** (~2 servings/week fatty fish; `≥ 250–300 mg/d` DHA in pregnancy/lactation; algae omega-3 for vegans/no-seafood). **Never** auto-recommend >1 g/d fish-oil pill stacks; surface a calm AFib caution above `1,000 mg/d` from supplements (never flagging whole fatty fish).

---

## Debate 3: Sodium on Low-Carb / Keto & Endurance vs. 24-Hour Urine Linearity
- **Performance Argument:** Early carb restriction causes natriuresis (Spark 1975 *NEJM*) and heavy endurance athletes lose `500–1,000+ mg/hr` of sodium in sweat (Baker 2017 *Sports Med*). Should low-carb and endurance profiles get a `3,000–4,500 mg/d` daily sodium target?
- **Clinical RCT Counterargument:** Spot-urine J-curves (PURE) were debunked by **He et al. (2018/2019)** as Kawasaki-formula artifacts. **Ma et al. (2022, *NEJM*, multiple 24-hour urines across 6 cohorts)** proved cardiovascular risk rises strictly linearly with sodium (**HR 1.18 per +1,000 mg**), falls linearly with potassium (**HR 0.82 per +1,000 mg**), and tracks `Na:K` ratio (**HR 1.62**). **SSaSS (Neal 2021 *NEJM*)** confirmed causal benefit from lowering `Na:K`. Many low-carb users also have occult hypertension or insulin resistance.
- **Resolution:** Reject blanket daily 3–4.5 g low-carb sodium targets. Keep default ceiling at **`2,300 mg/d`** (hard-locked in HTN, CKD, and Pregnancy). Allow **session-scoped** sweat buffers (`+500–750 mg/hr` for continuous `>60–90 min` heavy sweat in normotensive, non-pregnant athletes only — never on rest days) and an optional **2-week low-carb induction note** for normotensive users. Elevate unbiased **`Na:K` ratio** to a first-class metric.

---

## Debate 4: Magnesium — Body-Weight Scaling vs. Flat IOM RDA
- **Initial Proposal:** Scale Magnesium by lean/reference body weight (`~4.5 mg/kg`) citing Hunt & Johnson (2006, *AJCN*).
- **Primary-Data Verification:** Checking the raw metabolic-ward numbers in **Hunt & Johnson (2006, *AJCN*, 27 studies, N = 243)** revealed neutral magnesium balance occurred at **`165 mg/d` (`2.36 mg/kg/d`; 95% prediction interval `1.58–3.38 mg/kg/d`)** — substantially *lower* than IOM RDAs (`310–420 mg/d`). Even at the 95% upper bound (`3.38 mg/kg`), a 70 kg FFM lifter requires `237 mg/d` for neutral balance.
- **Resolution:** Retain flat **IOM RDAs (`310–320` F, `400–420` M, `350–360` Preg)** plus a modest **`+10%`** heuristic for heavy endurance sweat (Nielsen & Lukaski 2006). Keep food Magnesium strictly UL-free (`350 mg` UL applies exclusively to supplements).

---

## Debate 5: Protein Scaling in Obesity, Lean Cuts & Plant DIAAS
- **Tension:** Total-BW protein (`1.8–2.2 g/kg`) and ultra-high lean-cut targets (`3.1 g/kg FFM`) over-prescribe in BMI ≥ 30 and displace fiber/carbs without strong incremental RCT gains over `1.6–2.4 g/kg FFM`. Meanwhile, raw plant-protein DIAAS studies (Herreman 2020) evaluate isolated single proteins against infant reference patterns.
- **Resolution:** Anchor all protein equations to **FFM** (when BF% is known) or **height-based `RefBW`** (when BMI > 27.5 and BF% is unknown). Keep `.athletic` at **`2.4 g/kg FFM`** (up to `2.6` in lean cuts; remove legacy 260 g arbitrary cap in favor of `3.1 × FFM_kg` ceiling). Apply vegan **`+10%` DIAAS buffer** only when the user's base target is `< 1.6 g/kg` (already saturated at `≥ 1.8 g/kg`). Adopt **Stephens 2015 IAAO** in pregnancy (`1.2–1.5` early, `1.5–1.8` late), **Moore 2015 / Rafii 2015** floor `≥ 1.2 g/kg` for age `≥ 60`, and a **hard CKD safety override**.

---

## Debate 6: Choline — Strong Clinical Importance vs. 11.1% USDA Foundation Coverage
- **Clinical Argument:** Choline is critical for fetal neurodevelopment (**Caudill et al. 2018 *FASEB J*** RCT: `930 vs 480 mg/d` 3rd trimester) and liver health, especially for egg-free/vegan users.
- **Database Audit:** Direct queries against `usda.sqlite` revealed USDA Foundation Foods report Choline in only **11.1%** of entries — including `0/9` Foundation chicken breast rows and `0/2` Foundation salmon rows! Auto-alerting "Low Choline" would fabricate false deficiencies for clean whole-food eaters.
- **Resolution:** Fix search tie-breaking to prefer higher `reportedCount` (complete FNDDS rows over sparse Foundation rows), keep Choline as a **high-priority Pregnancy / Lactation / Egg-Free Profile Checklist** with Caudill 2018 guidance, and gate any automated Sunday Choline alert strictly at **`≥ 75%` calorie coverage across `≥ 5` logged days**.

---

## Debate 7: Pontzer (2021) Age Curve on Mifflin-St Jeor
- **Tension:** Pontzer et al. (2021, *Science*) showed FFM-adjusted expenditure stays flat ages 20–60 and declines `~0.7%/yr` after ~63, whereas Mifflin-St Jeor subtracts `5 kcal/yr` starting at age 20.
- **Resolution:** Do **not** remove `-5 × age` from Mifflin-St Jeor (whose intercept and slope were fitted jointly without BF%, so `-5 × age` proxies cross-sectional FFM loss). Instead, apply Pontzer's flat-to-63 / `−0.7%/yr` curve **exclusively** to FFM-based cold-start BMR formulas (Cunningham 1980/1991), and hand off to **Stage 2 Adaptive 28-Day Observed Burn** at Day 14+.
