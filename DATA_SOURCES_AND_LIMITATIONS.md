# Data Sources & Honest Database Limitations

Nutrition science is only as honest as the food composition database underneath it. Rather than pretending every barcode and restaurant meal has 40 verified lab measurements, this document publishes exact measured coverage from Plates' bundled offline USDA FoodData Central database (~9,000 foods across Foundation Foods, SR Legacy, and FNDDS Survey) and Open Food Facts barcodes.

---

## 1. Measured Coverage in Plates' Offline USDA Database

| Nutrient | USDA FDC ID(s) | Measured Coverage | Status in Plates |
| :--- | :---: | :---: | :--- |
| **Copper** | `1098` | **96.2%** | Tracked (Primary v2 + `Zn:Cu` safety guard) |
| **Vitamin B6** | `1175` | **95.1%** | Tracked (Primary v2 + EFSA 12 mg supp guard) |
| **Selenium** | `1103` | **91.8%** | Tracked (Primary v2 + EFSA 255 mcg U-curve guard) |
| **Retinol (Preformed Vit A)** | `1105` | **90.3%** | Hidden zero-false-positive Vit A UL guard |
| **Folic Acid (Synthetic)** | `1186` | **87.7%** | Hidden zero-false-positive Folate UL guard |
| **Omega-3 EPA + DHA** | `1278` + `1272` | **82.9%** | Tracked (Primary v2; note true DPA is `1280`, excluded from EPA+DHA) |
| **Vitamin E (α-Tocopherol)** | `1109` | **81.5%** *(100% FNDDS)* | Optional Secondary "More" *(requires exact-string `nutrient_nbr` mapping `"323"` vs `"323.99"`)* |
| **Vitamin K1 (Phylloquinone)** | `1185` | **77.8%** | Optional Secondary "More" + warfarin consistency note |
| **Choline** | `1180` | **74.1% overall** (**11.1% Foundation!**) | Profile Checklist (Pregnancy / Lactation / Egg-free); gated strictly at `≥75%` coverage before any low alert |
| **Leucine** | `1213` | **37.9%** (`0%` FNDDS) | **NOT auto-tracked** (modeled via total protein + vegan `+10%` DIAAS rule) |
| **Vitamin K2 (MK-4)** | `1184` | **4.9%** | **NOT auto-tracked** (qualitative food note only) |
| **Biotin** | `1176` | **0.9%** | **Excluded** |
| **Iodine** | `1100` | **0.4%** | **NOT auto-tracked** (Profile Checklist for Pregnancy, Lactation & Dairy+Seafood-free vegans) |
| **Soluble Fiber** | `1082` | **0.1%** | **Excluded** (total fiber tracked instead) |
| **Added Sugars** | `1235` | **0.0% USDA SQLite** *(FDA 2020 Barcodes + OCR)* | **Ceiling-only (`tooHigh`)** via barcode & label OCR; never proxied from total sugar |

---

## 2. Four Real-World Data Traps We Explicitly Engineered Against

### Trap 1: The USDA Foundation Sparsity Gap (e.g., Chicken Breast & Choline)
In USDA FoodData Central, newer **Foundation Foods** entries often analyze only a subset of nutrients (for example, `chicken breast, boneless skinless raw` in Foundation has `NULL` for Choline, Selenium, Vitamin D, Vitamin E, and EPA — whereas the corresponding FNDDS Survey entry is 100% populated).
- **Engineering fix:** Plates breaks exact search-score ties by **micronutrient completeness (`reportedCount`) first**, then dataset priority — surfacing complete FNDDS staples over sparse Foundation rows without corrupting provenance via fuzzy backfilling.

### Trap 2: Barcode `Na:K` Inflation (`sodium != nil`, `potassium == nil`)
Packaged barcodes report Sodium ~100% of the time, while older Open Food Facts records frequently omit Potassium (`nil` = unreported, **not** `0 mg`). Naively dividing `totalSodium / totalPotassium` artificially inflates `Na:K` and triggers false alarms.
- **Engineering fix:** `Na:K` is aggregated **strictly across dual-covered items** where *both* `sodium` and `potassium` are non-`nil` (retaining explicit `0.0` for salt/oil), and gated on `dualNaKCoverageFraction >= 0.70`.

### Trap 3: Proxying Total Sugar as Added Sugar
In FNDDS, **91.1%** (`4,949 / 5,431`) of foods contain nonzero total sugar (including apples, berries, plain Greek yogurt, and milk), while hundreds of FNDDS candies, sodas, and cookies lack `FDC 1235` (`added_sugars`).
- **Engineering fix:** Plates **never** treats total sugar as added sugar. Added sugars are parsed directly from FDA 2020 branded records (`FDC 1235`), Open Food Facts (`added-sugars_100g`), and on-device Nutrition Facts OCR (`"Includes Xg Added Sugars"`), clamped with `addedSugars <= totalSugar + 0.5`. Sunday alerts are **one-sided (`tooHigh` only)**, and Plates never awards a fake `"0 g added sugar"` badge when coverage is `< 70%`.

### Trap 4: Preformed Retinol vs. Beta-Carotene & Synthetic Folic Acid vs. Natural Folate
The IOM Tolerable Upper Intake Levels for Vitamin A (`3,000 mcg`) and Folate (`1,000 mcg`) apply **strictly** to preformed retinol and synthetic folic acid — **not** plant beta-carotene or natural food folate. Tracking only total `vitamin_a_rae` and total `folate_dfe` creates false toxicity alerts for anyone eating sweet potatoes and spinach.
- **Engineering fix:** Storing `retinol` (`1105`) and `folic_acid` (`1186`) directly in `usda.sqlite` (+36 KB total) makes both UL checks 100% clinically accurate with zero false alarms.
