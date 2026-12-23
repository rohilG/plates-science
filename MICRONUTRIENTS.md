# Micronutrients & Individualized Modifiers Specification (v2)

Plates tracks **16 primary micronutrients**, **1 derived clinical ratio (`Na:K`)**, and **3 hidden safety-guard columns** (`retinol`, `folic_acid`, `added_sugars`) backed by >77%–96% USDA FoodData Central coverage, while moving sparse-coverage nutrients (`choline`, `iodine`, `vitamin K2`) and clinical biomarkers (`ferritin`, `25(OH)D`, `holoTC/MMA`) to honest profile checklists rather than fabricating fake daily totals.

---

## 1. Complete Tracked Nutrient Matrix (16 Primary + 2 Optional Secondary)

### A. Core 12 Nutrients

| Nutrient | Unit | Adult Base Target (M / F) | Age / Life-Stage Adjustments | Diet / Lifestyle / Clinical Modifiers | Upper Limit / Safety Ceiling |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **Vitamin D** | mcg | **15** / **15** *(600 IU)* | `≥71y`: **20** *(800 IU)*; Pregnancy & `≥75y`: Endocrine Society 2024 empiric clinician guidance | Low sun / winter / darker skin / BMI ≥30: keep **15 mcg** base + calm note referencing `20–25 mcg (800–1,000 IU)` winter sufficiency kinetics (Cashman 2017; Tobias 2023) & clinician discussion; **never** auto-escalate to 50–75 mcg | Soft caution **`>50 mcg`** sustained w/o labs (Burt 2019 *JAMA*); hard UL **`100 mcg`** (4,000 IU); warn against high-dose intermittent boluses (Sanders 2010) |
| **Magnesium** | mg | **400** (`19–30`), **420** (`31+`) / **310** (`19–30`), **320** (`31+`) | Pregnancy: **350–360**; Lactation: **310–320** | High-sweat endurance: **`+10%`** heuristic (Nielsen & Lukaski 2006). *Hunt & Johnson 2006 metabolic-ward balance (`165 mg/d`, `2.36 mg/kg`) confirms no need to inflate above 420–460 mg.* | **Food: NO UL (NEVER flag!)**; Supplemental Mg only: **`350 mg/d`** (IOM 1997 osmotic diarrhea) |
| **Iron** | mg | **8** / **18** (`19–50`), **8** (`≥51`) | Pregnancy: **27**; Lactation: **9** | Light flow / hormonal contraception: **11**; Typical: **18**; Heavy flow: **18** + clinician ferritin note. Plant-based (`vegan` or `vegetarian` w/ no seafood): **`×1.8`**, **strictly capped `≤45 mg`** (IOM 2001). Endurance + female/plant: post-workout hepcidin timing note (3–6 h window; Peeling 2014 / Burden 2015) + ferritin check | **`45 mg/d`** total (GI + overload); caution on unprescribed supplemental iron `>18 mg/d` in men / postmenopausal women / hemochromatosis |
| **Potassium** | mg | **3,400** / **2,600** | Pregnancy: **2,900**; Lactation: **2,800** | High-sweat endurance (non-CKD): `+400 mg` whole-food focus. **CKD gate:** suppress all "push higher" alerts (hyperkalemia risk) | **Food: NO UL in healthy kidneys (NEVER flag!)**; CKD displays clinician-directed banner |
| **Sodium** | mg | **`≤ 2,300`** *(upper limit!)* | Always an upper limit (`isUpperLimit = true`) | **HTN / CKD / Pregnancy:** hard lock `≤2,300` (AHA `1,500–2,000` note for HTN). **Endurance (>60–90 min heavy sweat, normotensive & non-pregnant ONLY):** session-scoped `+500–750 mg/hr` (up to `+1,000` salty sweater; Baker 2017) — never rest-day inflation. **Low-carb:** no raised daily cap; normotensive 2-week induction note only | **`2,300 mg/d`** CDRR (NASEM 2019; Ma 2022 *NEJM* linear HR `1.18/+1,000 mg`; SSaSS Neal 2021) |
| **Calcium** | mg | **1,000** / **1,000** | `F ≥51` & `M ≥71`: **1,200**; `14–18`: **1,300**; Pregnancy/Lactation (19+): **1,000** | Dairy-free / vegan: prioritizes fortified tofu/plant milk/greens (food-first over pills due to WHI kidney-stone HR `1.17`) | **`2,500 mg/d`** (`19–50`), **`2,000 mg/d`** (`≥51`) — especially when supplemental Ca `>500 mg/d` |
| **Vitamin B12** | mcg | **2.4** / **2.4** | Pregnancy: **2.6**; Lactation: **2.8**; **`≥51y`**: crystalline B12 / fortified / supplement note (atrophic gastritis) | Vegan or `Vegetarian + No Dairy + No Eggs`: reliable B12 supplement or fortified foods strongly advised (Pawlak 2014; EFSA) | **NO UL (NEVER flag!)** |
| **Folate** | mcg DFE | **400** / **400** | Pregnancy / trying: **600** (highest clinical priority — NTD prevention); Lactation: **500** | Whole legumes & leafy greens first; prenatal folate guidance in pregnancy | **Natural food folate: NO UL (NEVER flag!)**; Synthetic `folic_acid` (`FDC 1186`) ONLY: **`1,000 mcg/d`** (masks B12 deficiency; Morris 2007 *AJCN*) |
| **Vitamin C** | mg | **90** / **75** | Pregnancy: **85**; Lactation: **120** | **Smoker / nicotine:** **`+35 mg/d`** (IOM 2000). Lifters: note to avoid chronic megadose (>500–1,000 mg) antioxidant pills immediately post-lift (Paulsen 2014 *J Physiol*) | **`2,000 mg/d`** (GI / kidney-stone oxalate risk) |
| **Zinc** | mg | **11** / **8** | Pregnancy: **11**; Lactation: **12** | Vegetarian: **`×1.25`**; Vegan (or `Vegetarian + No Dairy + No Eggs`): **`×1.50`** (phytate inhibition; IOM 2001). Always cross-checked against Copper (`Zn:Cu`) | **`40 mg/d`** total (suppresses CuZn-SOD & causes copper-deficiency anemia) |
| **Vitamin A** | mcg RAE | **900** / **700** | Pregnancy: **770**; Lactation: **1,300** | Whole carotenoid vegetables, eggs, dairy | **Plant beta-carotene: NO UL (NEVER flag!)**; Preformed `retinol` (`FDC 1105`) ONLY: **`3,000 mcg/d`** (Pregnancy caution **`>2,000–3,000 mcg`** teratogenicity; Rothman 1995 *NEJM*) |
| **Fiber** | g | **`max(25, 14/1k)`** | Pregnancy: **`≥28 g`**; capped at `45 g` | Hard **25 g floor** (Reynolds 2019 *Lancet* optimal 25–29 g/d) | **NO UL (NEVER flag!)** |

### B. 4 High-Coverage Additions (v2 — All >81% USDA Coverage)

| Nutrient | FDC ID(s) | USDA Cov. | Target (M / F) | Why It Earned a Slot | Safety Ceiling / Note |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **Omega-3 (EPA + DHA)** | `1278` + `1272` *(excl. `1280` DPA)* | **82.9%** | **250–500 mg/d** avg *(~2 fatty fish/wk; Preg/Lact ≥250–300 mg DHA)* | Strong cardiovascular & pregnancy neurodevelopment signal from whole fatty fish; algae omega-3 tip for vegans/no-seafood | **Whole fish: NO UL.** Supplemental fish-oil caution **`>1,000 mg/d` EPA+DHA**: **Gencer et al. 2021 *Circulation*** showed AFib **HR 1.49** at >1 g/d vs HR 1.12 at ≤1 g/d (plus VITAL/STRENGTH null) |
| **Selenium** | `1103` | **91.8%** | **55 mcg** (Preg **60**, Lact **70**) | Classic **U-shaped risk curve** (Rayman 2012 *Lancet*): guards both low intake and Brazil-nut / supplement overload | **EFSA 2023 UL: `255 mcg/d`** (stricter than IOM 400 mcg due to NPC trial T2DM HR 1.55; Stranges 2007 *Ann Intern Med*) |
| **Copper** | `1098` | **96.2%** | **900 mcg** (Preg **1,000**, Lact **1,300**) | Essential safety partner for lifters supplementing Zinc (`Zn:Cu` balance); near-complete USDA data | **`10,000 mcg/d`**; escalated priority whenever chronic Zinc `>20–40 mg/d` |
| **Vitamin B6** | `1175` | **95.1%** | **1.3 mg** (`19–50`), **1.7 M / 1.5 F** (`51+`), Preg **1.9** | Widespread silent toxicity from B-complexes, pre-workouts, and energy drinks | **Food: NO UL.** Supplemental/fortified B6 UL: **`12 mg/d`** (**EFSA 2023** peripheral neuropathy update vs outdated IOM 100 mg) |

### C. Derived Zero-Storage Clinical Ratio
- **`Na:K` Ratio (Sodium-to-Potassium):**
  - Computed **strictly** over logged foods where **both** `sodium` and `potassium` are non-`nil` (retaining explicit `0.0` such as salt/oils, excluding unreported barcode nulls), gated at **`dualNaKCoverageFraction >= 0.70`**.
  - Conversion: `molarRatio = (Na_mg / 22.99) / (K_mg / 39.10) ≈ 1.70 × (Na_mg / K_mg)`.
  - **Evidence:** **Ma et al. (2022, *NEJM*, 6 cohorts, multiple 24-hour urines, N = 10,709)** showed `Na:K` ratio predicted CVD events with **HR 1.62 per +1 unit** (linear across the entire range); **SSaSS (Neal et al. 2021, *NEJM*)** proved potassium-enriched salt substitution lowered stroke (`RR 0.86`), MACE (`RR 0.87`), and mortality (`RR 0.88`).
  - **Optimal:** Molar `≤ 1.0–1.2` (mass `≤ 0.60–0.70`). **Suppressed completely if `hasCKD == true`.**

### D. Optional Secondary "More" Nutrients (Not on Default Dashboard)
- **Vitamin E (`FDC 1109`, 81.5% coverage after `nbr` fix):** Target `15 mg` α-tocopherol. **Food: NO UL.** Supplemental caution **`> 180 mg/d` (~400 IU)** (**SELECT trial**, Klein et al. 2011 *JAMA*: prostate cancer **HR 1.17**; IOM UL `1,000 mg`).
- **Vitamin K1 (`FDC 1185`, 77.8% coverage):** AI `120 M / 90 F mcg` phylloquinone. **NO UL.** Displays warfarin/anticoagulant consistency note (keep intake steady, never abruptly swing).

---

## 2. Hidden Safety-Guard Columns (Zero Main-UI Clutter)

1. **`retinol` (`FDC 1105`, 90.3% USDA coverage):** Drives Vitamin A UL checks (`>3,000 mcg`, Pregnancy `>2,000–3,000 mcg`) with **zero false alarms on carrots, sweet potatoes, or spinach**.
2. **`folic_acid` (`FDC 1186`, 87.7% USDA coverage):** Drives Folate UL checks (`>1,000 mcg`) with **zero false alarms on natural food folate**.
3. **`added_sugars` (`FDC 1235`, FDA 2020 barcodes + OCR):** Drives one-sided Sunday `"Too High"` checks (`>40 g/d` or `>10% kcal`) with **zero proxy distortion from whole fruit or plain dairy**.

---

## 3. Profile Checklists & Biomarker Guidance (Honest Non-Tracked Nutrients)

Because USDA FoodData Central coverage is broken or incomplete for these nutrients, Plates refuses to invent fake progress bars and instead surfaces contextual, risk-triggered checklists:

- **Choline (`FDC 1180`, 74.1% overall but only 11.1% in USDA Foundation!):** Surfaced in Pregnancy (`450 mg` AI; **Caudill et al. 2018 *FASEB J*** 3rd-trimester RCT: `930 vs 480 mg/d` improved infant information-processing speed), Lactation (`550 mg`), and Egg-free/Vegan profiles. Only eligible for automated weekly low alerts if an individual user's logged Choline coverage clears `≥75%` across `≥5` days.
- **Iodine (`0.4%` USDA coverage):** Checklist prompt for **Pregnancy (`220 mcg`)**, **Lactation (`290 mcg`)**, and **Dairy + Seafood-free vegans** (Bath et al. 2013 *Lancet*): asks whether the user uses iodized salt or a 150 mcg prenatal (with excess-kelp caution).
- **Vitamin K2 (`4.9%` coverage):** Qualitative whole-food context (fermented foods, aged cheese); never tracked as a bar.
- **Contextual Blood-Lab Prompts (Never Nagging):**
  - **Serum Ferritin:** Premenopausal heavy-flow females, endurance runners, plant-based lifters.
  - **Serum 25(OH)D:** Clinician discussion for low-UV winter, BMI ≥30, pregnancy, or age ≥75y (honoring Demay 2024 against universal testing in asymptomatic healthy <75y adults).
  - **Active B12 (holoTC) / MMA:** Strict vegans and adults ≥51y.

---

## 4. Personalization Inputs (Clean Onboarding vs. Quiet Settings)

- **Onboarding (Uncluttered):** Sex, Age, Weight, Height, optional BF%, Activity, Goal Pace, Diet Pattern (`Omnivore`, `Vegetarian`, `Vegan`, `Low-Carb`), Food Exclusions (`Dairy`, `Eggs`, `Seafood`, `Red Meat`, `Gluten`, `Nuts`), Sun Exposure (`Low`, `Moderate`, `High`), High-Sweat Endurance, Female Flow / Pregnancy.
- **Quiet Settings → Clinical & Life-Stage Context (All default `false`):**
  1. `hasHypertension` (locks Na ≤2,300 mg; disables endurance/low-carb Na expansion)
  2. `hasCKD` (disables high protein & K/Na:K push-higher; shows renal clinician banner)
  3. `isSmoker` (`+35 mg/d` Vitamin C)
  4. `isLactating` (updates Fe `9`, Iodine `290`, Choline `550`, Vit A `1,300`, B12 `2.8`)
  5. Optional advanced flags: Prediabetes, Darker Skin / High Winter Latitude, Hormonal Contraception, Known Iron-Overload / Hemochromatosis, Warfarin / Anticoagulant.

---

## Key References
1. Demay MB, et al. Endocrine Society Clinical Practice Guideline on Vitamin D. *J Clin Endocrinol Metab.* 2024;109(8):1907–1947.
2. Manson JE, et al. (VITAL). *N Engl J Med.* 2019;380:33–44; LeBoff MS, et al. *N Engl J Med.* 2022;387:299–309.
3. Neale RE, et al. (D-Health). *Lancet Diabetes Endocrinol.* 2022;10(2):120–128.
4. Burt LA, et al. *JAMA.* 2019;322(8):736–745.
5. Sanders KM, et al. *JAMA.* 2010;303(18):1815–1822.
6. Cashman KD, et al. *Nutrients.* 2017;9(5):469.
7. Tobias DK, et al. *JAMA Netw Open.* 2023;6(1):e2250681.
8. Gencer B, et al. *Circulation.* 2021;144(24):1981–1990.
9. Nicholls SJ, et al. (STRENGTH). *JAMA.* 2020;324(22):2268–2280.
10. Ma Y, et al. *N Engl J Med.* 2022;386(3):252–263.
11. Neal B, et al. (SSaSS). *N Engl J Med.* 2021;385(12):1067–1077.
12. Hunt CD, Johnson LK. *Am J Clin Nutr.* 2006;84(4):843–852.
13. Nielsen FH, Lukaski HC. *Magnes Res.* 2006;19(3):180–189.
14. Peeling P, et al. *Int J Sport Nutr Exerc Metab.* 2014; Burden RJ, et al. *Br J Sports Med.* 2015.
15. Rayman MP. *Lancet.* 2012;379(9822):1256–1268; Stranges S, et al. *Ann Intern Med.* 2007;147(4):217–223.
16. EFSA Panel on Nutrition (NDA). Tolerable Upper Intake Level for Selenium (*EFSA J.* 2023;21(1):e07704) and Vitamin B6 (*EFSA J.* 2023;21(5):e08006).
17. Caudill MA, et al. *FASEB J.* 2018;32(4):2172–2180.
18. Rothman KJ, et al. *N Engl J Med.* 1995;333(21):1369–1373.
19. Morris MS, et al. *Am J Clin Nutr.* 2007;85(1):193–200.
20. Klein EA, et al. (SELECT). *JAMA.* 2011;306(14):1549–1556.
21. Bath SC, et al. *Lancet.* 2013;382(9889):331–337.
22. Baker LB. *Sports Med.* 2017;47(Suppl 1):111–128.
