# Macros & Energy Specification (v2)

Every calorie, energy-availability guardrail, protein, fat, carbohydrate, fiber, and added-sugar rule used by Plates, with exact formulas and primary peer-reviewed citations.

---

## 1. Reference Body Weight (`RefBW`) — Obesity-Safe Scaling

Scaling protein, fat floors, or minerals directly on raw total body weight dangerously over-prescribes nutrients for users with higher adiposity (e.g., 120 kg at 38% body fat would receive 240 g/day protein under naive `2.0 g/kg` math).

Plates computes an individualized lean/reference anchor:

- **When Body Fat % (`BF`) is known (valid range `4%–60%`):**
  - `FFM_kg = BW_kg * (1 - BF)`
  - `RefBW_kg = FFM_kg / 0.80` (for BW-equivalent formulas when `BF >= 0.30`; otherwise `FFM_kg` is used directly in FFM-native equations)
- **When Body Fat % is unknown and Height (`height_m`) is known:**
  - `IBW_kg = 22.0 * (height_m ^ 2)` *(smooth, sex-neutral reference at BMI 22)*
  - If `BW_kg > 1.25 * IBW_kg` (i.e., BMI > 27.5):
    - `RefBW_kg = IBW_kg + 0.25 * (BW_kg - IBW_kg)`
  - Else:
    - `RefBW_kg = BW_kg`

**Sanity check (120 kg, 1.75 m, 38% BF):**
- With BF% known: `FFM = 74.4 kg` → Athletic protein (`2.4 g/kg FFM`) = **179 g** (instead of 240–264 g).
- Without BF%: `IBW = 67.4 kg`, `RefBW = 80.5 kg` → Standard protein (`1.8 g/kg RefBW`) = **145 g**.

---

## 2. Energy Expenditure (Two-Stage Architecture)

### Stage 1: Cold-Start BMR (Days 1–13)
1. **Body Fat % known + Moderate or High Activity (`.moderate`, `.veryActive`):**
   - **Cunningham (1980):** `BMR = 500 + 22.0 * FFM_kg`
   - *Rationale:* Validation studies in lean, resistance-trained adults show Cunningham (1980) outperforms lower-intercept formulas (Cunningham 1980 *AJCN*; Jagim et al. 2018 *JISSN*; O'Neill et al. 2023).
2. **Body Fat % known + Sedentary or Light Activity (`.sedentary`, `.light`):**
   - **Cunningham (1991) / Katch-McArdle:** `BMR = 370 + 21.6 * FFM_kg`
3. **Pontzer Age Curve (applied ONLY to FFM-based BMR formulas):**
   - **Pontzer et al. (2021, *Science*, N = 6,421 doubly labeled water):** FFM-adjusted energy expenditure is flat from age 20 through ~60, then declines **~0.7%/year** after age ~63.
   - For `age > 63`: `BMR *= max(0.85, 1.0 - 0.007 * (age - 63))`
4. **Body Fat % unknown:**
   - **Mifflin-St Jeor (1990, *AJCN*):** `BMR = 10 * BW_kg + 6.25 * height_cm - 5 * age + sexOffset` (`+5` male, `-161` female, `-78` unspecified).
   - *Important:* We deliberately do **not** zero out Mifflin-St Jeor's `-5 * age` term, because without a BF% input its intercept and age slope were jointly fitted on cross-sectional cohorts where age proxies FFM decline; removing `-5 * age` alone systematically overpredicts RMR in sedentary 40–60y adults.

### Stage 2: Adaptive 28-Day Observed Burn (Day 14+)
- Once 14+ complete days of food and weight logs exist, Plates replaces formula TDEE with observed expenditure estimated via the **Hall (2008, 2011) & Forbes** body-composition energy-density model (`rhoEff`).
- **Metabolic adaptation / diet-break prompt:** If `observedTDEE < 0.88 * formulaTDEE` during a sustained deficit (≥6–8 weeks), Plates surfaces a calm diet-break suggestion.

---

## 3. Energy Availability (RED-S) Safety Guardrail

A flat `1,200 kcal` floor is blind to active, lean athletes: a 55 kg female runner at 20% BF (`44 kg FFM`) eating `1,200 kcal` while burning `400 kcal/day` running operates at **18 kcal/kg FFM/day** — deep inside Relative Energy Deficiency in Sport (RED-S), where LH pulsatility, T3, IGF-1, and bone formation drop within 5 days (Loucks & Thuma 2003 *JCEM*; Mountjoy et al. 2023 *BJSM*).

Conversely, enforcing `EA >= 30` on high-adiposity users safely losing fat would trap them above an appropriate deficit because endogenous adipose stores supply energy.

**Exact Guardrail Formula:**
- `sexFloor = (sex == .male) ? 1500 : 1200`
- `baseFloor = max(sexFloor, bmr * 0.85)`
- `isLeanOrAthletic = (validBF && ((sex == .male && bf <= 0.22) || (sex != .male && bf <= 0.30))) || (!validBF && bmi < 27.0) || highSweatEndurance`
- If `validBF != nil && isLeanOrAthletic`:
  - `eaFloor = 30.0 * FFM_kg + conservativeDailyEEE`
  - `floorKcal = max(baseFloor, eaFloor)`
- Else:
  - `floorKcal = baseFloor`

*(Framed in-app as an energy-availability guardrail, not a razor-sharp individual cliff; chronic low EA sensitivity varies by sex, adiposity, and duration.)*

---

## 4. Protein Specification

**Hard Clinical Override — Chronic Kidney Disease (`hasCKD == true`):**
- Disables athletic/high-protein presets (`1.4–2.2+ g/kg`). Displays a clinician-directed advisory (`0.8–1.0 g/kg RefBW`; KDIGO 2024) and instructs the user to follow their nephrologist/renal dietitian.

**Pregnancy & Lactation Override (Overrides Cut Presets):**
- **Stephens et al. (2015, *J Nutr*, IAAO):** Outdated IOM pregnancy RDA (`1.1 g/kg`) underestimates true requirement (`EAR 1.22 g/kg` early → `1.52 g/kg` late).
- Early pregnancy (1st–2nd trimester): **`1.2–1.5 g/kg`** pre-pregnancy `RefBW`
- Late pregnancy (3rd trimester): **`1.5–1.8 g/kg`** pre-pregnancy `RefBW`
- Lactation: **`1.6–1.7 g/kg`** `RefBW`

**General & Athletic Adults (Non-CKD, Non-Pregnant):**

| Profile / Strategy | Known FFM Formula | Unknown BF% Formula (`RefBW`) | Primary Evidence |
| :--- | :--- | :--- | :--- |
| **Baseline / General Health** | `1.4–1.6 g/kg FFM` | `1.2–1.4 g/kg RefBW` | Humayun et al. 2007 *AJCN* (IAAO ~1.2); Tagawa et al. 2021 *Nutr Rev* (inflection ~1.3) |
| **Standard Lifter (Maintain / Gain)** | `2.0–2.2 g/kg FFM` | `1.6–1.8 g/kg RefBW` | Morton et al. 2018 *BJSM* (breakpoint `1.62`, upper 95% CI `2.20`); Nunes et al. 2022 *J Cachexia Sarcopenia Muscle* |
| **Athletic / Deficit** | `2.4 g/kg FFM` (up to `2.6` in lean cuts) | `1.8–2.2 g/kg RefBW` | Helms et al. 2014 *IJSNEM*; Hector & Phillips 2018 *IJSNEM* |
| **Older Adults (`age >= 60`)** | Floor `>= 1.5 g/kg FFM` | Floor `>= 1.2 g/kg RefBW` (`>= 1.6` if lifting) | Rafii et al. 2015 *J Nutr* (IAAO `1.29`); Moore et al. 2015 *J Gerontol A* (`~0.40 g/kg/meal` MPS cue) |
| **Plant-Based (`isEffectivelyVegan`)** | `+10%` **only** if base `< 1.6 g/kg` | `+10%` **only** if base `< 1.6 g/kg` | Herreman et al. 2020 *Food Sci Nutr* (DIAAS ~0.75–0.85; already saturated at `>= 1.8 g/kg`) |

- **Upper cap:** Replaces legacy arbitrary `260 g` cap with **`min(target, 3.1 * FFM_kg)`** so large lean athletes are not clipped, while displaying a calm note to check kidney function (eGFR) on chronic intakes `> 2.6 g/kg RefBW`.
- **Per-meal distribution:** Flexible! **Trommelen et al. (2023, *Cell Reports Medicine*)** showed no hard 30 g anabolic absorption ceiling per meal; total daily intake dominates, with an optional `~0.40 g/kg/meal` cue for adults ≥60y.

---

## 5. Fat, Saturated Fat, Carbohydrates, Fiber & Added Sugar

### Dietary Fat (Hormonal Floor)
- **Whittaker & Wu (2021, *J Steroid Biochem Mol Biol*):** Meta-analysis of controlled diets showed very-low-fat intakes (<20% kcal) reduced total testosterone (`SMD −0.38`, ~10–15%) and free testosterone (`SMD −0.37`).
- **Floor:** `fatFloorG = max(0.6 * RefBW_kg, 0.7 * FFM_kg)` (capped pragmatically so fat never exceeds feasible remaining calories on steep cuts).
- Default preference presets: Higher Carb (`22%`), Balanced (`27%`), Higher Fat (`33%`).

### Saturated Fat
- **Target ceiling:** `satFatMaxG = max(10, round(targetKcal * 0.10 / 9.0))` (`≤10% kcal`; **Hooper et al. 2020 *Cochrane***: reducing saturated fat lowered cardiovascular events by **17%, RR 0.83**, strongest when replaced with PUFA; Ference et al. 2017 *Eur Heart J*).
- **Sunday alert threshold:** **`> 12%` of weekly kcal** sustained.
- **Food-matrix nuance (Astrup et al. 2020 *JACC*):** Plates notes that whole fermented dairy (yogurt, cheese) shows neutral/beneficial CVD associations compared with butter, palm oil, and processed meats — so swaps prioritize cooking oils and processed fats first.

### Carbohydrates
- Calculated as the energy-budget filler: `carbsG = max(0, (targetKcal - proteinG * 4 - fatG * 9) / 4.0)`.
- Optional weekday training/rest carb cycling (`+8%` up to `+250 kcal` on training days, offset on rest days to preserve weekly average).
- For endurance athletes (`!lowCarb`), optional fueling check against **Thomas et al. (2016, *ACSM/AND/DC*)** guidelines (`3–5` light, `5–7` moderate, `6–10` high, `8–12 g/kg RefBW` extreme).

### Dietary Fiber
- **Formula:** `fiberG = min(45, max(25, round((targetKcal / 1000.0) * 14.0)))` (`>= 28 g` in pregnancy).
- **Why the 25 g hard floor:** Pure `14 g / 1,000 kcal` drops to `21 g` on a 1,500 kcal cut. **Reynolds et al. (2019, *The Lancet*, 185 prospective studies + 58 RCTs)** found peak reduction in all-cause mortality, CVD, T2DM, and colorectal cancer at **25–29 g/day**, with additional benefit above 30 g/day.

### Added / Free Sugars
- **Target reference ceiling:** **`≤ 25 g/day`** (ideal, **Huang et al. 2023 *BMJ*** umbrella review linking free sugars to 45 harmful health outcomes) and **`< 10% kcal`** (**WHO 2015** strong recommendation).
- **Endurance exemption:** Intra-workout carbohydrate fuel (gels, sports drink mix) logged during continuous >60 min endurance sessions is excluded from resting added-sugar warnings.
- **Data honesty:** Because USDA FoodData Central SQLite lacks `added_sugars` (`FDC 1235`), Plates tracks added sugars from FDA 2020 barcodes & Nutrition Facts OCR and uses them for **one-sided "Too High" alerts only** (`> 40 g/day` or `> 10% kcal`), never claiming `"0 g added sugar"` when coverage is incomplete.

---

## Key References
1. Cunningham JJ. *Am J Clin Nutr.* 1980;33(11):2372–2374; *Am J Clin Nutr.* 1991;54(6):963–969.
2. Mifflin MD, St Jeor ST, et al. *Am J Clin Nutr.* 1990;51(2):241–247.
3. Pontzer H, et al. *Science.* 2021;373(6556):808–812.
4. Hall KD. *Am J Physiol Endocrinol Metab.* 2008; *Lancet.* 2011;378(9793):826–837.
5. Loucks AB, Thuma JR. *J Clin Endocrinol Metab.* 2003;88(1):297–311.
6. Mountjoy M, et al. IOC Consensus Statement on RED-S. *Br J Sports Med.* 2023;57(17):1073–1097.
7. Morton RW, et al. *Br J Sports Med.* 2018;52(6):376–384.
8. Tagawa R, et al. *Nutr Rev.* 2021;79(1):66–75.
9. Helms ER, et al. *Int J Sport Nutr Exerc Metab.* 2014;24(2):127–138.
10. Humayun MA, et al. *Am J Clin Nutr.* 2007;86(4):995–1002.
11. Moore DR, et al. *J Gerontol A Biol Sci Med Sci.* 2015;70(1):57–62.
12. Rafii M, et al. *J Nutr.* 2015;145(1):18–24.
13. Stephens TV, et al. *J Nutr.* 2015;145(1):73–78.
14. Herreman L, et al. *Food Sci Nutr.* 2020;8(10):5379–5391.
15. Trommelen J, et al. *Cell Rep Med.* 2023;4(12):101324.
16. Whittaker J, Wu K. *J Steroid Biochem Mol Biol.* 2021;210:105878.
17. Hooper L, et al. *Cochrane Database Syst Rev.* 2020;(8):CD011737.
18. Astrup A, et al. *J Am Coll Cardiol.* 2020;76(7):844–857.
19. Reynolds A, et al. *Lancet.* 2019;393(10170):434–445.
20. Huang Y, et al. *BMJ.* 2023;381:e071609.
21. Thomas DT, Erdman KA, Burke LM. *Med Sci Sports Exerc.* 2016;48(3):543–568.
