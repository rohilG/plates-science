# Sunday Weekly Recap: "Loose & High-Signal" Rules (v2)

Day-to-day micronutrient totals fluctuate wildly — eating salmon on Tuesday and spinach on Thursday is completely normal. Plates stays quiet Monday through Saturday and evaluates a **calm, loose 7-day average every Sunday**.

**Core Contract:** Plates NEVER nags you for missing an RDA by 10% (e.g., hitting 88% of Magnesium). It speaks up **only** when your logged week shows a genuinely low intake (anchored to the **Estimated Average Requirement — EAR**) or a genuinely elevated intake with real physiological risk — and **never** cries wolf on sparse barcodes or harmless whole foods.

---

## 1. Universal Data-Quality Gates (Silence Over Noise)

Before any **"Too Low"** suggestion can fire, **all** of the following gates must pass:

1. **Logged-Day Gate (`>= 5 of 7` complete days):**
   - A day counts as complete if `loggedKcal >= max(1000, 0.70 * BMR)`.
   - Weekly averages **always divide by complete logged days, NEVER by 7** (skipping Saturday never tanks your average by 14%).
   - If `< 5` complete days were logged, Plates suppresses nutrient nudges and shows one calm line: *"Log 5+ days next week to unlock your weekly nutrient check-in."*
2. **Per-Nutrient Coverage Gate (`nutrientCoverageFraction >= 0.75`):**
   - At least **75% of your weekly logged calories** must come from foods that actually report *that specific nutrient* (non-`nil`).
   - Example: if 60% of your week came from scanned packaged barcodes that omit Magnesium, Plates refuses to tell you your Magnesium is low.
3. **Unbiased Dual-Coverage `Na:K` Gate (`dualNaKCoverageFraction >= 0.70`):**
   - `Na:K` is computed **strictly** across items where **both** `sodium` AND `potassium` are non-`nil` (retaining explicit `0.0` like table salt or olive oil, excluding `nil` barcode gaps).
   - Fires only when those dual-covered items represent `>= 70%` of weekly logged calories and `dualKSum > 0`.
4. **One-Sided Monotonicity Exception for `"Too High"` Alerts:**
   - Missing nutrients (`nil`) can only *underestimate* true intake, never overestimate it. Therefore, verified **`tooHigh`** safety alerts (e.g., `addedSugars > 40 g/d`, `sodium > 2,500 mg/d`, `retinol > 3,000 mcg/d`, `folicAcid > 1,000 mcg/d`) are mathematically **false-positive-free at any coverage** and still fire when observed intake crosses the ceiling.
5. **Body-Store Smoothing & Hysteresis:**
   - Fat-soluble / long-half-life nutrients (**Vitamin D, Vitamin A, Vitamin B12**) require **2 consecutive low weeks (14-day rolling average)** before speaking up.
   - Mild `< 15%` below-EAR nudges prefer 2-week persistence so a single travel week stays silent.

---

## 2. Exact `tooLow` Triggers (7-Day Average, Post-Gates)

Anchored to **IOM EAR** (median requirement where inadequacy probability actually rises), NOT noisy 90% RDA cutoffs.

| Nutrient | `tooLow` Trigger (7-Day Avg) | Special Rules & Exceptions |
| :--- | :--- | :--- |
| **Vitamin D** | **`< 10 mcg`** *(14-day rolling)* | Suppressed if `sunExposure == .high`; `< 7.5 mcg` if `.moderate`; paired with calm clinician/winter note |
| **Magnesium** | **`< EAR`** (`330` M 19–30, `350` M 31+, `255` F 19–30, `265` F 31+, `290–300` Preg) | Food-first suggestion (pumpkin seeds, legumes, dark leafy greens, oats) |
| **Iron** | **M / F ≥51:** `< 6.0 mg` · **F 19–50:** `< 11.0 mg` *(high priority `< 8.1`)* · **Preg:** `< 22.0 mg` | Plant-based `×1.8` (alert capped `≤ 40–45 mg`); pairs with Vitamin C & clinician ferritin note if chronic |
| **Potassium** | **`< 65% AI`** (`< 2,210` M, `< 1,690` F, `< 1,885` Preg) **OR** `Na:K molar > 2.2` | **Completely suppressed if `hasCKD == true`!** Never uses the word "deficient" (AI only) |
| **Sodium** | **NEVER routinely!** | Only surfaces a mild training-hydration note if `< 1,200 mg` during a heavy-sweat endurance week (non-HTN, non-pregnant) |
| **Calcium** | **`< EAR`** (`800` 19–50 / M 51–70; `1,000` F ≥51 / M ≥71; `1,100` 14–18) | Food-first suggestion (dairy, calcium-set tofu, fortified milk, greens) |
| **Vitamin B12** | **`< EAR`** (`2.0` adults, `2.2` Preg — *14-day rolling*) | Pattern check for vegans & adults ≥51y |
| **Folate** | **`< EAR`** (`320` adults, `520` Preg mcg DFE) | Top clinical priority in pregnancy |
| **Vitamin C** | **`< EAR`** (`75` M, `60` F, `70` Preg; **`+35` if smoker**) | Whole fruit & vegetables |
| **Zinc** | **`< EAR`** (`9.4` M, `6.8` F, `9.5` Preg; `×1.25` veg / `×1.5` vegan) | Diet- & exclusion-aware whole-food swap |
| **Vitamin A** | **`< EAR`** (`625` M, `500` F, `550` Preg mcg RAE — *14-day rolling*) | Whole carotenoid vegetables / eggs |
| **Selenium** | **`< 45 mcg`** *(Preg `< 49`)* | Whole fish, eggs, oats, or 1–2 Brazil nuts/wk (never daily handfuls!) |
| **Copper** | **`< 700 mcg`** | Escalated priority when chronic Zinc `> 20 mg/d` |
| **Vitamin B6** | **`< EAR`** (`1.1` 19–50; `1.4` M / `1.3` F 51+) | Poultry, bananas, chickpeas, potatoes |
| **Fiber** | **`< max(20 g, 0.70 × target)`** | Never says "deficient" (AI); whole-plant swap |
| **EPA + DHA** | **`< 150 mg/d`** *(soft biweekly nudge)* | Suggests ~2 servings/wk fatty fish (or algae omega-3 if vegan/no-seafood); never pushes >1 g/d fish-oil pills |
| **Protein** *(macro)* | **`< 1.0 g/kg RefBW`** (general) / **`< 1.2`** (`≥60y`) / **`< 0.75 × plan`** (active) | **Suppressed if `hasCKD == true`!** Never scolds hitting `1.65` vs `1.8 g/kg` |
| **Energy Availability** | **`EA < 30 kcal/kg FFM/d`** *(7-day avg)* | **ONLY** for lean / normal-weight or endurance athletes with known BF% |

---

## 3. Exact `tooHigh` Triggers (Real Physiological Harm ONLY)

| Nutrient | `tooHigh` Trigger (7-Day Avg) | Clinical Guard & Scope |
| :--- | :--- | :--- |
| **Sodium** | **`> 2,500 mg/d`** (`> 2,300` if HTN/CKD/Preg; `> 3,400` heavy-sweat non-HTN training wk) **OR** `Na:K molar > 2.2` (`mass > 1.30`) | Tier A cardiovascular risk (Ma 2022 *NEJM*; SSaSS Neal 2021) |
| **Saturated Fat** | **`> 12%` of weekly kcal** sustained | Softens framing if top source is fermented dairy (yogurt/cheese; Astrup 2020) vs butter/processed fats |
| **Added Sugars** | **`> 40 g/d`** **OR** **`> 10%` of weekly kcal** *(non-workout)* | Excludes >60 min intra-workout carb fuel; one-sided monotonicity applies |
| **Preformed Retinol (`1105`)** | **`> 3,000 mcg/d`** (`> 2,000–3,000` in Pregnancy) | **STRICTLY `retinol` column — NEVER carotenoids!** |
| **Synthetic Folic Acid (`1186`)** | **`> 1,000 mcg/d`** | **STRICTLY `folic_acid` column — NEVER natural food folate!** |
| **Vitamin D** | **`> 100 mcg/d`** *(4,000 IU)* hard; soft lab note **`> 50 mcg/d`** sustained | Burt 2019 *JAMA* radial BMD loss; Sanders 2010 bolus falls |
| **Selenium** | **`> 255 mcg/d`** | EFSA 2023 UL; Rayman 2012 U-curve / NPC trial T2DM risk |
| **Zinc** | **`> 40 mg/d`** | Copper-depletion anemia risk (check Copper / `Zn:Cu`) |
| **Iron** | **`> 45 mg/d`** total *(or unprescribed supp `> 18 mg/d` in men / postmeno / hemochromatosis)* | GI toxicity & iron-overload risk |
| **Calcium** | **`> 2,500 mg/d`** (`> 2,000` if `≥51y`) | Escalated especially when supplemental Ca `> 500 mg/d` (WHI kidney stones HR 1.17) |
| **Vitamin B6 (supp)** | **`> 12 mg/d`** from `.supplement` / energy drinks | **EFSA 2023 neuropathy UL — NEVER whole-food B6!** |
| **Magnesium (supp)** | **`> 350 mg/d`** from `.supplement` ONLY | **IOM osmotic diarrhea UL — NEVER whole-food Mg!** |
| **Vitamin E (supp)** | **`> 180 mg/d`** *(~400 IU)* from `.supplement` | **SELECT prostate cancer HR 1.17 — NEVER whole-food Vit E!** |
| **EPA + DHA (supp)** | **`> 1,000 mg/d`** from fish-oil supplements | **Gencer 2021 *Circulation* AFib HR 1.49 — NEVER whole fatty fish!** |
| **Vitamin C (supp)** | **`> 2,000 mg/d`** | GI / kidney-stone oxalate risk |

---

## 4. Hard Whole-Food "NEVER FLAG TOO HIGH" Blacklist

Plates guarantees it will **never** emit a "too high" warning for any of the following from whole foods:
1. **Whole-food Magnesium** (nuts, greens, oats, legumes)
2. **Natural food Folate** (spinach, lentils, avocados)
3. **Vitamin B12** (any whole-food or standard intake)
4. **Plant Beta-Carotene / Carotenoids** (carrots, sweet potatoes, squash)
5. **Dietary Fiber**
6. **Whole-food Potassium** *(in healthy kidneys; CKD uses a clinician-directed banner instead)*
7. **Whole-food Vitamin C**
8. **Whole-food Vitamin E**
9. **Whole-food Vitamin B6**
10. **Whole-food Vitamin K** *(warfarin users receive a steady-intake note only)*
11. **Whole fatty fish EPA + DHA** (salmon, sardines, mackerel)
12. **Intrinsic sugars in whole fruit and plain dairy**

---

## 5. Volume Cap, Priority Ranking & Tone

- **Maximum suggestions per Sunday:** **`≤ 2–3` calm notes total** (at most **1** *"Worth adding"*, at most **1** *"Worth easing back"*, plus an optional steady highlight).
- **Quiet by default:** When zero triggers fire, Plates displays a single calm line: *"Everything looks steady this week — no changes needed."*
- **Priority order when multiple triggers fire:**
  1. Clinical safety (Pregnancy retinol/folate/iron → HTN/CKD guardrails → chronic sodium/sat fat/added sugar)
  2. High-impact EAR gaps (Iron, B12, Calcium, Vitamin D)
  3. Trace & lifestyle patterns (Magnesium, Potassium, Fiber, Zinc, Selenium, Copper, B6, EPA+DHA)
- **Whole-food swaps respect exclusions:** Every suggestion dynamically filters out any food excluded by the user's diet pattern or `Foods You Don't Eat` preferences (e.g., never suggesting salmon to a low-carb user who excluded seafood, or yogurt to a dairy-free user).
