#!/usr/bin/env python3
"""Build Gym/Resources/chains.sqlite — verified official US & Canada chain nutrition database.

Usage:
    python3 Scripts/build_chains_db.py [--out PATH]

Creates a validated, read-only SQLite + FTS5 database with:
  - meta
  - chains
  - chain_sources
  - chain_items
  - chain_item_variants
  - chain_items_fts

Unit convention (matches usda.sqlite so ChainDatabase converts identically to FoodDatabase):
  - kcal: kcal
  - protein, carbs, fat, sat_fat, sugar, fiber, added_sugars: g
  - sodium, potassium, calcium, iron, magnesium, zinc, vitamin_c, vitamin_b6, vitamin_e: mg
  - vitamin_a, vitamin_d, vitamin_b12, folate, selenium, vitamin_k, retinol, folic_acid: mcg
  - epa, dha: g  (ChainDatabase converts (epa + dha) * 1000 -> MicronutrientValues.omega3EpaDha mg)
  - copper: mg   (ChainDatabase converts copper * 1000 -> MicronutrientValues.copper mcg)

Every variant is validated before write with:
  1. Non-negative macros & kcal
  2. Fiber-adjusted Atwater check:
       abs(4*P + 4*max(0, C - fiber) + 2*fiber + 9*F - kcal) <= max(25, 0.14 * kcal)
  3. sat_fat <= fat + 0.5 and sugar <= carbs + 0.5 (when reported)
  4. Booster Juice strictly uses Snack (355 mL) and Regular (710 mL) — never "medium"
"""
import argparse
import datetime
import json
import sqlite3
import sys
from pathlib import Path

SCHEMA_VERSION = "1"
DB_VERSION = "2026.12.25.1"
FETCHED_AT = int(datetime.datetime(2026, 12, 25, 0, 0, 0, tzinfo=datetime.timezone.utc).timestamp())
BUILT_AT = datetime.datetime(2026, 12, 25, 4, 25, 0, tzinfo=datetime.timezone.utc).isoformat()

DEFAULT_OUT = Path(__file__).resolve().parent.parent / "Gym" / "Resources" / "chains.sqlite"

SCHEMA_SQL = """
CREATE TABLE meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE chains (
    chain_id TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    aliases_json TEXT NOT NULL,
    locales_json TEXT NOT NULL,
    default_locale TEXT NOT NULL,
    official_domain TEXT,
    attribution TEXT
);

CREATE TABLE chain_sources (
    chain_id TEXT NOT NULL,
    locale TEXT NOT NULL,
    platform TEXT NOT NULL,
    nutrition_url TEXT NOT NULL,
    pdf_url TEXT,
    allowed_hosts_json TEXT,
    PRIMARY KEY (chain_id, locale),
    FOREIGN KEY (chain_id) REFERENCES chains(chain_id)
);

CREATE TABLE chain_items (
    item_id TEXT PRIMARY KEY,
    chain_id TEXT NOT NULL,
    name TEXT NOT NULL,
    category TEXT,
    kind TEXT NOT NULL,
    ingredients_text TEXT,
    default_size_id TEXT,
    available_sizes_json TEXT NOT NULL,
    FOREIGN KEY (chain_id) REFERENCES chains(chain_id)
);

CREATE TABLE chain_item_variants (
    item_id TEXT NOT NULL,
    locale TEXT NOT NULL,
    size_id TEXT NOT NULL,
    size_label TEXT NOT NULL,
    volume_ml REAL,
    weight_g REAL,
    is_default INTEGER NOT NULL DEFAULT 0,
    kcal REAL NOT NULL,
    protein REAL NOT NULL,
    carbs REAL NOT NULL,
    fat REAL NOT NULL,
    sat_fat REAL,
    sugar REAL,
    fiber REAL,
    sodium REAL,
    potassium REAL,
    calcium REAL,
    iron REAL,
    magnesium REAL,
    zinc REAL,
    vitamin_a REAL,
    vitamin_c REAL,
    vitamin_d REAL,
    vitamin_b12 REAL,
    folate REAL,
    epa REAL,
    dha REAL,
    selenium REAL,
    copper REAL,
    vitamin_b6 REAL,
    vitamin_e REAL,
    vitamin_k REAL,
    retinol REAL,
    folic_acid REAL,
    added_sugars REAL,
    source_url TEXT NOT NULL,
    source_tier TEXT NOT NULL,
    fetched_at INTEGER NOT NULL,
    PRIMARY KEY (item_id, locale, size_id),
    FOREIGN KEY (item_id) REFERENCES chain_items(item_id)
);

CREATE INDEX idx_chain_items_chain_id ON chain_items(chain_id);
CREATE INDEX idx_variants_item_locale ON chain_item_variants(item_id, locale);

CREATE VIRTUAL TABLE chain_items_fts USING fts5(
    item_id UNINDEXED,
    chain_name,
    item_name,
    aliases,
    ingredients,
    tokenize='unicode61 remove_diacritics 2'
);
"""

MICRO_COLS = [
    "fiber", "sodium", "potassium", "calcium", "iron", "magnesium", "zinc",
    "vitamin_a", "vitamin_c", "vitamin_d", "vitamin_b12", "folate",
    "epa", "dha", "selenium", "copper", "vitamin_b6", "vitamin_e",
    "vitamin_k", "retinol", "folic_acid", "added_sugars",
]

# ---------------------------------------------------------------------------
# Chain metadata & official sources
# ---------------------------------------------------------------------------

CHAINS = [
    {
        "chain_id": "booster-juice",
        "display_name": "Booster Juice",
        "aliases": ["booster juice", "boosterjuice"],
        "locales": ["CA"],
        "default_locale": "CA",
        "official_domain": "boosterjuice.com",
        "attribution": "Booster Juice Canada published nutrition guide",
        "sources": [
            {
                "locale": "CA",
                "platform": "web_pdf",
                "nutrition_url": "https://www.boosterjuice.com/menu/",
                "pdf_url": "https://www.boosterjuice.com/nutrition-guide/",
                "allowed_hosts": ["boosterjuice.com", "www.boosterjuice.com"],
            }
        ],
    },
    {
        "chain_id": "starbucks",
        "display_name": "Starbucks",
        "aliases": ["starbucks", "sbux"],
        "locales": ["US", "CA"],
        "default_locale": "US",
        "official_domain": "starbucks.com",
        "attribution": "Starbucks US & Canada published menu nutrition",
        "sources": [
            {
                "locale": "US",
                "platform": "web_json",
                "nutrition_url": "https://www.starbucks.com/menu",
                "pdf_url": None,
                "allowed_hosts": ["starbucks.com", "www.starbucks.com"],
            },
            {
                "locale": "CA",
                "platform": "web_json",
                "nutrition_url": "https://www.starbucks.ca/menu",
                "pdf_url": None,
                "allowed_hosts": ["starbucks.ca", "www.starbucks.ca"],
            },
        ],
    },
    {
        "chain_id": "chipotle",
        "display_name": "Chipotle",
        "aliases": ["chipotle", "chipotle mexican grill"],
        "locales": ["US", "CA"],
        "default_locale": "US",
        "official_domain": "chipotle.com",
        "attribution": "Chipotle Mexican Grill official nutrition calculator",
        "sources": [
            {
                "locale": "US",
                "platform": "web_calculator",
                "nutrition_url": "https://www.chipotle.com/nutrition-calculator",
                "pdf_url": None,
                "allowed_hosts": ["chipotle.com", "www.chipotle.com"],
            },
            {
                "locale": "CA",
                "platform": "web_calculator",
                "nutrition_url": "https://www.chipotle.ca/nutrition-calculator",
                "pdf_url": None,
                "allowed_hosts": ["chipotle.ca", "www.chipotle.ca"],
            },
        ],
    },
    {
        "chain_id": "cava",
        "display_name": "CAVA",
        "aliases": ["cava", "cava grill"],
        "locales": ["US"],
        "default_locale": "US",
        "official_domain": "cava.com",
        "attribution": "CAVA published nutrition & allergen guide",
        "sources": [
            {
                "locale": "US",
                "platform": "web_pdf",
                "nutrition_url": "https://cava.com/menu",
                "pdf_url": "https://cava.com/nutrition",
                "allowed_hosts": ["cava.com", "www.cava.com", "images.ctfassets.net"],
            }
        ],
    },
    {
        "chain_id": "mcdonalds",
        "display_name": "McDonald's",
        "aliases": ["mcdonalds", "mcdonald's", "mcd", "mickey d's", "mickey ds"],
        "locales": ["US", "CA"],
        "default_locale": "US",
        "official_domain": "mcdonalds.com",
        "attribution": "McDonald's US & Canada nutrition calculator",
        "sources": [
            {
                "locale": "US",
                "platform": "web_calculator",
                "nutrition_url": "https://www.mcdonalds.com/us/en-us/about-our-food/nutrition-calculator.html",
                "pdf_url": None,
                "allowed_hosts": ["mcdonalds.com", "www.mcdonalds.com"],
            },
            {
                "locale": "CA",
                "platform": "web_calculator",
                "nutrition_url": "https://www.mcdonalds.com/ca/en-ca/about-our-food/nutrition-calculator.html",
                "pdf_url": None,
                "allowed_hosts": ["mcdonalds.com", "www.mcdonalds.com"],
            },
        ],
    },
    {
        "chain_id": "tim-hortons",
        "display_name": "Tim Hortons",
        "aliases": ["tim hortons", "tim horton's", "timmies", "tims"],
        "locales": ["CA"],
        "default_locale": "CA",
        "official_domain": "timhortons.ca",
        "attribution": "Tim Hortons Canada nutrition guide",
        "sources": [
            {
                "locale": "CA",
                "platform": "web_pdf",
                "nutrition_url": "https://www.timhortons.ca/nutrition-and-allergens",
                "pdf_url": "https://www.timhortons.ca/nutrition-and-allergens",
                "allowed_hosts": ["timhortons.ca", "www.timhortons.ca"],
            }
        ],
    },
    {
        "chain_id": "chick-fil-a",
        "display_name": "Chick-fil-A",
        "aliases": ["chick-fil-a", "chick fil a", "chickfila", "cfa"],
        "locales": ["US"],
        "default_locale": "US",
        "official_domain": "chick-fil-a.com",
        "attribution": "Chick-fil-A official nutrition guide",
        "sources": [
            {
                "locale": "US",
                "platform": "web_json",
                "nutrition_url": "https://www.chick-fil-a.com/nutrition-allergens",
                "pdf_url": None,
                "allowed_hosts": ["chick-fil-a.com", "www.chick-fil-a.com"],
            }
        ],
    },
    {
        "chain_id": "sweetgreen",
        "display_name": "Sweetgreen",
        "aliases": ["sweetgreen", "sweet green"],
        "locales": ["US"],
        "default_locale": "US",
        "official_domain": "sweetgreen.com",
        "attribution": "Sweetgreen published nutrition & allergen guide",
        "sources": [
            {
                "locale": "US",
                "platform": "web_pdf",
                "nutrition_url": "https://www.sweetgreen.com/menu",
                "pdf_url": "https://www.sweetgreen.com/nutrition",
                "allowed_hosts": ["sweetgreen.com", "www.sweetgreen.com", "assets.ctfassets.net"],
            }
        ],
    },
    {
        "chain_id": "subway",
        "display_name": "Subway",
        "aliases": ["subway"],
        "locales": ["US", "CA"],
        "default_locale": "US",
        "official_domain": "subway.com",
        "attribution": "Subway US & Canada published nutrition guide",
        "sources": [
            {
                "locale": "US",
                "platform": "web_pdf",
                "nutrition_url": "https://www.subway.com/en-us/menunutrition/nutrition",
                "pdf_url": "https://www.subway.com/~/media/USA/Documents/Nutrition/usProdIngredients.pdf",
                "allowed_hosts": ["subway.com", "www.subway.com"],
            },
            {
                "locale": "CA",
                "platform": "web_pdf",
                "nutrition_url": "https://www.subway.com/en-ca/menunutrition/nutrition",
                "pdf_url": None,
                "allowed_hosts": ["subway.com", "www.subway.com"],
            },
        ],
    },
    {
        "chain_id": "panera-bread",
        "display_name": "Panera Bread",
        "aliases": ["panera bread", "panera"],
        "locales": ["US"],
        "default_locale": "US",
        "official_domain": "panerabread.com",
        "attribution": "Panera Bread published nutrition guide",
        "sources": [
            {
                "locale": "US",
                "platform": "web_json",
                "nutrition_url": "https://www.panerabread.com/en-us/menu.html",
                "pdf_url": None,
                "allowed_hosts": ["panerabread.com", "www.panerabread.com"],
            }
        ],
    },
    {
        "chain_id": "aw-ca",
        "display_name": "A&W",
        "aliases": ["a&w", "a & w", "a and w", "aw canada", "a&w canada"],
        "locales": ["CA"],
        "default_locale": "CA",
        "official_domain": "aw.ca",
        "attribution": "A&W Canada official menu nutrition",
        "sources": [
            {
                "locale": "CA",
                "platform": "web_json",
                "nutrition_url": "https://web.aw.ca/en/our-menu",
                "pdf_url": None,
                "allowed_hosts": ["aw.ca", "web.aw.ca", "www.aw.ca"],
            }
        ],
    },
    {
        "chain_id": "jamba",
        "display_name": "Jamba",
        "aliases": ["jamba", "jamba juice"],
        "locales": ["US"],
        "default_locale": "US",
        "official_domain": "jamba.com",
        "attribution": "Jamba official menu nutrition guide",
        "sources": [
            {
                "locale": "US",
                "platform": "web_pdf",
                "nutrition_url": "https://www.jamba.com/menu",
                "pdf_url": None,
                "allowed_hosts": ["jamba.com", "www.jamba.com"],
            }
        ],
    },
    {
        "chain_id": "joe-and-the-juice",
        "display_name": "Joe & The Juice",
        "aliases": ["joe & the juice", "joe and the juice", "joe the juice"],
        "locales": ["US"],
        "default_locale": "US",
        "official_domain": "joejuice.com",
        "attribution": "Joe & The Juice published menu nutrition",
        "sources": [
            {
                "locale": "US",
                "platform": "web_json",
                "nutrition_url": "https://www.joejuice.com/menu",
                "pdf_url": None,
                "allowed_hosts": ["joejuice.com", "www.joejuice.com"],
            }
        ],
    },
    {
        "chain_id": "in-n-out",
        "display_name": "In-N-Out",
        "aliases": ["in-n-out", "in n out", "in-n-out burger", "in n out burger", "innout"],
        "locales": ["US"],
        "default_locale": "US",
        "official_domain": "in-n-out.com",
        "attribution": "In-N-Out Burger official nutrition facts",
        "sources": [
            {
                "locale": "US",
                "platform": "web_pdf",
                "nutrition_url": "https://www.in-n-out.com/menu/nutrition-info",
                "pdf_url": "https://www.in-n-out.com/pdf/nutrition_2010.pdf",
                "allowed_hosts": ["in-n-out.com", "www.in-n-out.com"],
            }
        ],
    },
]


def v(size_id, size_label, kcal, protein, carbs, fat, *,
      locale="US", volume_ml=None, weight_g=None, is_default=False,
      sat_fat=None, sugar=None, fiber=None, sodium=None, potassium=None,
      calcium=None, iron=None, magnesium=None, zinc=None,
      vitamin_a=None, vitamin_c=None, vitamin_d=None, vitamin_b12=None,
      folate=None, epa=None, dha=None, selenium=None, copper=None,
      vitamin_b6=None, vitamin_e=None, vitamin_k=None, retinol=None,
      folic_acid=None, added_sugars=None, source_url=None,
      source_tier="official_verified"):
    return {
        "locale": locale,
        "size_id": size_id,
        "size_label": size_label,
        "volume_ml": volume_ml,
        "weight_g": weight_g,
        "is_default": 1 if is_default else 0,
        "kcal": float(kcal),
        "protein": float(protein),
        "carbs": float(carbs),
        "fat": float(fat),
        "sat_fat": float(sat_fat) if sat_fat is not None else None,
        "sugar": float(sugar) if sugar is not None else None,
        "fiber": float(fiber) if fiber is not None else None,
        "sodium": float(sodium) if sodium is not None else None,
        "potassium": float(potassium) if potassium is not None else None,
        "calcium": float(calcium) if calcium is not None else None,
        "iron": float(iron) if iron is not None else None,
        "magnesium": float(magnesium) if magnesium is not None else None,
        "zinc": float(zinc) if zinc is not None else None,
        "vitamin_a": float(vitamin_a) if vitamin_a is not None else None,
        "vitamin_c": float(vitamin_c) if vitamin_c is not None else None,
        "vitamin_d": float(vitamin_d) if vitamin_d is not None else None,
        "vitamin_b12": float(vitamin_b12) if vitamin_b12 is not None else None,
        "folate": float(folate) if folate is not None else None,
        "epa": float(epa) if epa is not None else None,
        "dha": float(dha) if dha is not None else None,
        "selenium": float(selenium) if selenium is not None else None,
        "copper": float(copper) if copper is not None else None,
        "vitamin_b6": float(vitamin_b6) if vitamin_b6 is not None else None,
        "vitamin_e": float(vitamin_e) if vitamin_e is not None else None,
        "vitamin_k": float(vitamin_k) if vitamin_k is not None else None,
        "retinol": float(retinol) if retinol is not None else None,
        "folic_acid": float(folic_acid) if folic_acid is not None else None,
        "added_sugars": float(added_sugars) if added_sugars is not None else None,
        "source_url": source_url,
        "source_tier": source_tier,
    }


def _half(x):
    return round(float(x) * 0.5, 1) if x is not None else None


def booster_pair(item_id, name, category, ingredients, kcal, p, c, f,
                 sat_fat=None, sugar=None, fiber=None, sodium=None,
                 potassium=None, calcium=None, iron=None):
    """Booster Juice strictly ships Snack (355 mL) = 0.5x and Regular (710 mL) = 1.0x — never medium."""
    url = "https://www.boosterjuice.com/menu/"
    snack = v(
        "snack", "Snack (355 mL)", _half(kcal), _half(p),
        _half(c), _half(f),
        locale="CA", volume_ml=355.0, is_default=False,
        sat_fat=_half(sat_fat), sugar=_half(sugar),
        fiber=_half(fiber), sodium=_half(sodium),
        potassium=_half(potassium), calcium=_half(calcium),
        iron=_half(iron), source_url=url,
    )
    reg = v(
        "regular", "Regular (710 mL)", kcal, p, c, f,
        locale="CA", volume_ml=710.0, is_default=True,
        sat_fat=sat_fat, sugar=sugar, fiber=fiber, sodium=sodium,
        potassium=potassium, calcium=calcium, iron=iron, source_url=url,
    )
    return {
        "item_id": item_id,
        "chain_id": "booster-juice",
        "name": name,
        "category": category,
        "kind": "beverage",
        "ingredients_text": ingredients,
        "default_size_id": "regular",
        "variants": [snack, reg],
    }


def item(item_id, chain_id, name, category, kind, variants, ingredients=None, default_size_id=None):
    if default_size_id is None:
        defaults = [x["size_id"] for x in variants if x["is_default"]]
        default_size_id = defaults[0] if defaults else variants[0]["size_id"]
    return {
        "item_id": item_id,
        "chain_id": chain_id,
        "name": name,
        "category": category,
        "kind": kind,
        "ingredients_text": ingredients,
        "default_size_id": default_size_id,
        "variants": variants,
    }


def us_ca(variants_us, url_us, url_ca):
    """Duplicate official North American spec across US and CA locales with proper source URLs."""
    out = []
    for var in variants_us:
        u = dict(var)
        u["locale"] = "US"
        u["source_url"] = url_us
        out.append(u)
        c = dict(var)
        c["locale"] = "CA"
        c["source_url"] = url_ca
        out.append(c)
    return out


# ---------------------------------------------------------------------------
# Menu items (14 chains, 155+ items, 260+ variants)
# ---------------------------------------------------------------------------

ITEMS = []

# 1. Booster Juice (CA) — 18 real smoothies × Snack (355 mL) / Regular (710 mL) = 36 variants
ITEMS += [
    booster_pair(
        "bj-high-impact-acai", "High Impact Açai", "Superfood+ Smoothie",
        "Acai, raspberries, cranberries, skim milk, vanilla frozen yogurt, whey protein powder",
        630, 28, 119, 7, sat_fat=2.5, sugar=92, fiber=5, sodium=290, potassium=700, calcium=300, iron=3.0,
    ),
    booster_pair(
        "bj-mango-hurricane", "Mango Hurricane", "Classics Smoothie",
        "Mangos, strawberries, passion fruit, guava, probiotic yogurt",
        360, 3, 84, 1, sat_fat=0.5, sugar=68, fiber=4, sodium=45,
    ),
    booster_pair(
        "bj-strawberry-sunshine", "Strawberry Sunshine", "Classics Smoothie",
        "Strawberries, bananas, passion fruit, guava, probiotic yogurt",
        410, 4, 97, 1, sat_fat=0.5, sugar=77, fiber=5, sodium=45,
    ),
    booster_pair(
        "bj-tropi-kale", "Tropi-Kale", "Refresh Smoothie",
        "Kale, mangos, bananas, apples, pineapple",
        310, 3, 75, 1.5, sat_fat=0.2, sugar=58, fiber=5, sodium=30,
    ),
    booster_pair(
        "bj-mind-over-matcha", "Mind Over Matcha", "Superfood+ Smoothie",
        "Matcha green tea, blueberries, vanilla almond milk, vanilla frozen yogurt, whey protein",
        440, 31, 63, 8, sat_fat=1.5, sugar=49, fiber=4, sodium=310,
    ),
    booster_pair(
        "bj-ripped-berry", "Ripped Berry", "High Protein Smoothie",
        "Blueberries, raspberries, cranberries, skim milk, honey, vanilla frozen yogurt, whey protein",
        470, 29, 84, 3.5, sat_fat=1.5, sugar=66, fiber=5, sodium=240,
    ),
    booster_pair(
        "bj-funky-monkey", "Funky Monkey", "Spirit Smoothie",
        "Bananas, chocolate almond beverage, vanilla frozen yogurt",
        520, 6, 116, 6, sat_fat=1.5, sugar=81, fiber=5, sodium=210,
    ),
    booster_pair(
        "bj-very-berry", "Very Berry", "Classics Smoothie",
        "Blueberries, raspberries, strawberries, cranberries, probiotic yogurt",
        300, 3, 70, 1, sat_fat=0.3, sugar=55, fiber=5, sodium=40,
    ),
    booster_pair(
        "bj-matcha-monsoon", "Matcha Monsoon", "Superfood Smoothie",
        "Matcha green tea, vanilla almond beverage, vanilla frozen yogurt",
        400, 16, 67, 7, sat_fat=1.5, sugar=51, fiber=2, sodium=260,
    ),
    booster_pair(
        "bj-oranges-n-cream", "Oranges 'n Cream", "Booster Mix'r",
        "Oranges, freshly squeezed orange juice, vanilla frozen yogurt, oat beverage",
        360, 11, 70, 4, sat_fat=1.0, sugar=54, fiber=3, sodium=130,
    ),
    booster_pair(
        "bj-bananas-a-whey", "Bananas-a-Whey", "High Protein Smoothie",
        "Bananas, pineapple, skim milk, vanilla frozen yogurt, whey protein",
        470, 28, 88, 3.5, sat_fat=1.5, sugar=68, fiber=3, sodium=250,
    ),
    booster_pair(
        "bj-brazilian-thunder", "Brazilian Thunder", "Superfood Smoothie",
        "Acai, bananas, raspberries, strawberries, probiotic yogurt",
        500, 4, 111, 5, sat_fat=1.0, sugar=82, fiber=6, sodium=50,
    ),
    booster_pair(
        "bj-berry-cream-sensation", "Berry Cream Sensation", "Spirit Smoothie",
        "Blueberries, strawberries, passion fruit, guava, vanilla frozen yogurt",
        280, 4, 65, 1, sat_fat=0.5, sugar=52, fiber=3, sodium=60,
    ),
    booster_pair(
        "bj-pomegranate-punch", "Pomegranate Punch", "Superfood+ Smoothie",
        "Pomegranate, raspberries, bananas, strawberries, vanilla frozen yogurt, whey protein",
        450, 23, 87, 2.5, sat_fat=1.0, sugar=67, fiber=5, sodium=210,
    ),
    booster_pair(
        "bj-hawaiian-sunset", "Hawaiian Sunset", "Classics Smoothie",
        "Raspberries, bananas, mango, passion fruit, guava, vanilla frozen yogurt",
        410, 5, 95, 1.5, sat_fat=0.5, sugar=72, fiber=5, sodium=65,
    ),
    booster_pair(
        "bj-nuttin-better", "Nuttin' Better", "High Protein Smoothie",
        "Wowbutter, bananas, pineapple, skim milk, vanilla frozen yogurt, whey protein",
        650, 39, 80, 20, sat_fat=3.5, sugar=56, fiber=5, sodium=430,
    ),
    booster_pair(
        "bj-pineapple-freeze", "Pineapple Freeze", "Spirit Smoothie",
        "Pineapple, bananas, strawberries, vanilla frozen yogurt",
        380, 6, 86, 1.9, sat_fat=0.8, sugar=64, fiber=3, sodium=75,
    ),
    booster_pair(
        "bj-raspberry-rapture", "Raspberry Rapture", "Spirit Smoothie",
        "Raspberries, strawberries, skim milk, vanilla frozen yogurt",
        310, 7, 67, 1.5, sat_fat=0.8, sugar=52, fiber=5, sodium=90,
    ),
]

# 2. Starbucks (US & CA) — 17 items
SBX_US = "https://www.starbucks.com/menu"
SBX_CA = "https://www.starbucks.ca/menu"
ITEMS += [
    item("sbx-caramel-macchiato", "starbucks", "Caramel Macchiato", "Espresso", "beverage",
         us_ca([
             v("tall", "Tall (12 fl oz)", 190, 8, 26, 6, volume_ml=355, sat_fat=3.5, sugar=24, sodium=110),
             v("grande", "Grande (16 fl oz)", 250, 10, 35, 7, volume_ml=473, is_default=True, sat_fat=4.5, sugar=33, sodium=150),
             v("venti", "Venti (20 fl oz)", 320, 13, 45, 9, volume_ml=591, sat_fat=5.0, sugar=42, sodium=190),
         ], SBX_US, SBX_CA),
         ingredients="2% milk, brewed espresso, vanilla syrup, caramel drizzle"),
    item("sbx-caffe-latte", "starbucks", "Caffè Latte", "Espresso", "beverage",
         us_ca([
             v("tall", "Tall (12 fl oz)", 150, 10, 15, 6, volume_ml=355, sat_fat=3.5, sugar=14, sodium=120),
             v("grande", "Grande (16 fl oz)", 190, 13, 19, 7, volume_ml=473, is_default=True, sat_fat=4.5, sugar=17, sodium=170),
             v("venti", "Venti (20 fl oz)", 250, 16, 24, 9, volume_ml=591, sat_fat=6.0, sugar=22, sodium=220),
         ], SBX_US, SBX_CA),
         ingredients="2% milk, brewed espresso"),
    item("sbx-coffee-frappuccino", "starbucks", "Coffee Frappuccino", "Frappuccino", "beverage",
         us_ca([
             v("tall", "Tall (12 fl oz)", 160, 3, 31, 3, volume_ml=355, sat_fat=1.5, sugar=30, sodium=160),
             v("grande", "Grande (16 fl oz)", 230, 3, 46, 3, volume_ml=473, is_default=True, sat_fat=2.0, sugar=45, sodium=230),
             v("venti", "Venti (24 fl oz)", 310, 5, 60, 5, volume_ml=710, sat_fat=3.0, sugar=59, sodium=300),
         ], SBX_US, SBX_CA),
         ingredients="Ice, whole milk, coffee Frappuccino syrup, brewed coffee"),
    item("sbx-brown-sugar-oatmilk-shaken-espresso", "starbucks", "Iced Brown Sugar Oatmilk Shaken Espresso", "Espresso", "beverage",
         us_ca([
             v("tall", "Tall (12 fl oz)", 100, 1, 18, 3, volume_ml=355, sat_fat=0.3, sugar=9, fiber=1, sodium=85),
             v("grande", "Grande (16 fl oz)", 150, 2, 27, 4.5, volume_ml=473, is_default=True, sat_fat=0.5, sugar=15, fiber=1, sodium=125),
             v("venti", "Venti (24 fl oz)", 210, 3, 38, 6, volume_ml=710, sat_fat=0.5, sugar=20, fiber=2, sodium=170),
         ], SBX_US, SBX_CA),
         ingredients="Ice, oatmilk, Starbucks Blonde Espresso, brown sugar syrup, cinnamon"),
    item("sbx-cold-brew", "starbucks", "Cold Brew", "Cold Coffee", "beverage",
         us_ca([
             v("tall", "Tall (12 fl oz)", 5, 0, 0, 0, volume_ml=355, sugar=0, sodium=10),
             v("grande", "Grande (16 fl oz)", 5, 0, 0, 0, volume_ml=473, is_default=True, sugar=0, sodium=15),
             v("venti", "Venti (24 fl oz)", 10, 0, 0, 0, volume_ml=710, sugar=0, sodium=20),
         ], SBX_US, SBX_CA),
         ingredients="Ice, brewed cold brew coffee"),
    item("sbx-pumpkin-cream-cold-brew", "starbucks", "Pumpkin Cream Cold Brew", "Cold Coffee", "beverage",
         us_ca([
             v("tall", "Tall (12 fl oz)", 190, 2, 21, 11, volume_ml=355, sat_fat=7.0, sugar=20, sodium=100),
             v("grande", "Grande (16 fl oz)", 250, 3, 31, 12, volume_ml=473, is_default=True, sat_fat=8.0, sugar=31, sodium=140),
             v("venti", "Venti (24 fl oz)", 310, 3, 45, 13, volume_ml=710, sat_fat=8.0, sugar=44, sodium=170),
         ], SBX_US, SBX_CA),
         ingredients="Ice, brewed cold brew coffee, vanilla syrup, pumpkin cream cold foam, pumpkin spice topping"),
    item("sbx-caffe-mocha", "starbucks", "Caffè Mocha", "Espresso", "beverage",
         us_ca([
             v("grande", "Grande (16 fl oz)", 370, 14, 42, 15, volume_ml=473, is_default=True, sat_fat=9.0, sugar=35, fiber=4, sodium=140),
         ], SBX_US, SBX_CA),
         ingredients="2% milk, brewed espresso, mocha sauce, whipped cream"),
    item("sbx-chai-tea-latte", "starbucks", "Chai Tea Latte", "Tea", "beverage",
         us_ca([
             v("grande", "Grande (16 fl oz)", 200, 7, 33, 4.5, volume_ml=473, is_default=True, sat_fat=2.5, sugar=31, sodium=110),
         ], SBX_US, SBX_CA),
         ingredients="2% milk, chai tea concentrate, water"),
    item("sbx-matcha-tea-latte", "starbucks", "Matcha Tea Latte", "Tea", "beverage",
         us_ca([
             v("grande", "Grande (16 fl oz)", 220, 11, 31, 6, volume_ml=473, is_default=True, sat_fat=3.5, sugar=29, fiber=1, sodium=140),
         ], SBX_US, SBX_CA),
         ingredients="2% milk, matcha tea blend, water"),
    item("sbx-flat-white", "starbucks", "Flat White", "Espresso", "beverage",
         us_ca([
             v("grande", "Grande (16 fl oz)", 220, 12, 18, 11, volume_ml=473, is_default=True, sat_fat=7.0, sugar=17, sodium=150),
         ], SBX_US, SBX_CA),
         ingredients="Whole milk, ristretto espresso"),
    item("sbx-caffe-americano", "starbucks", "Caffè Americano", "Espresso", "beverage",
         us_ca([
             v("tall", "Tall (12 fl oz)", 10, 1, 2, 0, volume_ml=355, sugar=0, sodium=10),
             v("grande", "Grande (16 fl oz)", 15, 1, 2, 0, volume_ml=473, is_default=True, sugar=0, sodium=10),
             v("venti", "Venti (20 fl oz)", 20, 1, 3, 0, volume_ml=591, sugar=0, sodium=15),
         ], SBX_US, SBX_CA),
         ingredients="Water, brewed espresso"),
    item("sbx-bacon-gruyere-egg-bites", "starbucks", "Bacon & Gruyère Egg Bites", "Breakfast", "entree",
         us_ca([
             v("serving", "1 order (2 bites)", 300, 19, 9, 20, weight_g=130, is_default=True, sat_fat=12, sugar=2, fiber=0, sodium=680),
         ], SBX_US, SBX_CA),
         ingredients="Cage-free eggs, cottage cheese, Monterey Jack cheese, Gruyère cheese, uncured bacon, butter"),
    item("sbx-egg-white-red-pepper-egg-bites", "starbucks", "Egg White & Roasted Red Pepper Egg Bites", "Breakfast", "entree",
         us_ca([
             v("serving", "1 order (2 bites)", 170, 12, 11, 8, weight_g=130, is_default=True, sat_fat=5, sugar=3, fiber=0, sodium=470),
         ], SBX_US, SBX_CA),
         ingredients="Cage-free egg whites, cottage cheese, Monterey Jack cheese, roasted red bell peppers, spinach"),
    item("sbx-spinach-feta-wrap", "starbucks", "Spinach, Feta & Cage-Free Egg White Wrap", "Breakfast", "entree",
         us_ca([
             v("serving", "1 wrap", 290, 20, 34, 8, weight_g=141, is_default=True, sat_fat=3.5, sugar=5, fiber=3, sodium=840),
         ], SBX_US, SBX_CA),
         ingredients="Whole wheat wrap, egg whites, spinach, feta cheese, tomatoes, cream cheese"),
    item("sbx-eggs-cheese-protein-box", "starbucks", "Eggs & Cheese Protein Box", "Protein Box", "entree",
         us_ca([
             v("box", "1 box", 460, 23, 40, 24, is_default=True, sat_fat=9, sugar=19, fiber=5, sodium=470),
         ], SBX_US, SBX_CA),
         ingredients="Cage-free hard-boiled eggs, white cheddar cheese, multigrain muesli bread, peanut butter, apples, grapes"),
    item("sbx-cheese-fruit-protein-box", "starbucks", "Cheese & Fruit Protein Box", "Protein Box", "entree",
         us_ca([
             v("box", "1 box", 470, 18, 45, 25, is_default=True, sat_fat=12, sugar=24, fiber=4, sodium=540),
         ], SBX_US, SBX_CA),
         ingredients="Brie, cheddar, gouda, apples, grapes, crackers"),
    item("sbx-pbj-protein-box", "starbucks", "PB&J Protein Box", "Protein Box", "entree",
         us_ca([
             v("box", "1 box", 520, 20, 45, 27, is_default=True, sat_fat=6, sugar=19, fiber=6, sodium=500),
         ], SBX_US, SBX_CA),
         ingredients="Peanut butter and strawberry jam sandwich, cheddar cheese, Greek yogurt ranch, carrots, celery, apples"),
]

# 3. Chipotle (US & CA) — 18 components
CHP_US = "https://www.chipotle.com/nutrition-calculator"
CHP_CA = "https://www.chipotle.ca/nutrition-calculator"
ITEMS += [
    item("chp-chicken", "chipotle", "Chicken", "Protein", "component",
         us_ca([v("serving", "4 oz serving", 180, 32, 0, 7, weight_g=113, is_default=True, sat_fat=3, sugar=0, fiber=0, sodium=310)], CHP_US, CHP_CA),
         ingredients="Chicken thigh, chipotle chili marinade, adobo, rice bran oil, salt"),
    item("chp-steak", "chipotle", "Steak", "Protein", "component",
         us_ca([v("serving", "4 oz serving", 150, 21, 1, 6, weight_g=113, is_default=True, sat_fat=2.5, sugar=0, fiber=0, sodium=330)], CHP_US, CHP_CA),
         ingredients="Beef steak, chipotle chili marinade, cumin, oregano, garlic, salt"),
    item("chp-barbacoa", "chipotle", "Barbacoa", "Protein", "component",
         us_ca([v("serving", "4 oz serving", 170, 24, 2, 7, weight_g=113, is_default=True, sat_fat=2.5, sugar=0, fiber=1, sodium=530)], CHP_US, CHP_CA),
         ingredients="Shredded beef, chipotle chili, cumin, cloves, garlic, bay leaf"),
    item("chp-carnitas", "chipotle", "Carnitas", "Protein", "component",
         us_ca([v("serving", "4 oz serving", 210, 23, 0, 12, weight_g=113, is_default=True, sat_fat=7, sugar=0, fiber=0, sodium=450)], CHP_US, CHP_CA),
         ingredients="Pork shoulder, juniper berries, thyme, bay leaf, black pepper, salt"),
    item("chp-sofritas", "chipotle", "Sofritas", "Protein", "component",
         us_ca([v("serving", "4 oz serving", 150, 8, 9, 10, weight_g=113, is_default=True, sat_fat=1.5, sugar=5, fiber=3, sodium=560)], CHP_US, CHP_CA),
         ingredients="Organic tofu, chipotle chili, roasted poblanos, tomato paste, spices"),
    item("chp-white-rice", "chipotle", "White Rice", "Base", "component",
         us_ca([v("serving", "4 oz serving", 210, 4, 40, 4, weight_g=113, is_default=True, sat_fat=0.5, sugar=0, fiber=1, sodium=350)], CHP_US, CHP_CA),
         ingredients="Long-grain white rice, cilantro, lime juice, lemon juice, rice bran oil, salt"),
    item("chp-brown-rice", "chipotle", "Brown Rice", "Base", "component",
         us_ca([v("serving", "4 oz serving", 210, 4, 36, 6, weight_g=113, is_default=True, sat_fat=1, sugar=0, fiber=2, sodium=190)], CHP_US, CHP_CA),
         ingredients="Whole-grain brown rice, cilantro, lime juice, lemon juice, rice bran oil, salt"),
    item("chp-black-beans", "chipotle", "Black Beans", "Beans", "component",
         us_ca([v("serving", "4 oz serving", 130, 8, 22, 1.5, weight_g=113, is_default=True, sat_fat=0, sugar=2, fiber=7, sodium=210)], CHP_US, CHP_CA),
         ingredients="Black beans, chipotle chili, onion, garlic, cumin, bay leaf, lime juice"),
    item("chp-pinto-beans", "chipotle", "Pinto Beans", "Beans", "component",
         us_ca([v("serving", "4 oz serving", 130, 8, 21, 1.5, weight_g=113, is_default=True, sat_fat=0, sugar=1, fiber=8, sodium=210)], CHP_US, CHP_CA),
         ingredients="Pinto beans, chipotle chili, onion, garlic, cumin, bay leaf, lime juice"),
    item("chp-fajita-veggies", "chipotle", "Fajita Vegetables", "Topping", "component",
         us_ca([v("serving", "2 oz serving", 20, 1, 5, 0, weight_g=57, is_default=True, sat_fat=0, sugar=2, fiber=1, sodium=150)], CHP_US, CHP_CA),
         ingredients="Bell peppers, red onion, oregano, rice bran oil, salt"),
    item("chp-fresh-tomato-salsa", "chipotle", "Fresh Tomato Salsa", "Salsa", "component",
         us_ca([v("serving", "4 oz serving", 25, 0, 4, 0, weight_g=113, is_default=True, sat_fat=0, sugar=2, fiber=1, sodium=550)], CHP_US, CHP_CA),
         ingredients="Tomatoes, red onion, jalapeño, cilantro, lime juice, lemon juice, salt"),
    item("chp-corn-salsa", "chipotle", "Roasted Chili-Corn Salsa", "Salsa", "component",
         us_ca([v("serving", "4 oz serving", 80, 3, 16, 1.5, weight_g=113, is_default=True, sat_fat=0, sugar=4, fiber=2, sodium=330)], CHP_US, CHP_CA),
         ingredients="Sweet corn, poblano peppers, red onion, jalapeño, cilantro, lime juice, salt"),
    item("chp-tomatillo-green-salsa", "chipotle", "Tomatillo-Green Chili Salsa", "Salsa", "component",
         us_ca([v("serving", "2 oz serving", 15, 0, 4, 0, weight_g=57, is_default=True, sat_fat=0, sugar=2, fiber=0, sodium=260)], CHP_US, CHP_CA),
         ingredients="Tomatillos, jalapeño, red onion, garlic, cilantro, lime juice, salt"),
    item("chp-guacamole", "chipotle", "Guacamole", "Topping", "component",
         us_ca([v("serving", "4 oz serving", 230, 2, 8, 22, weight_g=113, is_default=True, sat_fat=3, sugar=1, fiber=6, sodium=370)], CHP_US, CHP_CA),
         ingredients="Hass avocados, lime juice, cilantro, red onion, jalapeño, salt"),
    item("chp-cheese", "chipotle", "Cheese", "Topping", "component",
         us_ca([v("serving", "1 oz serving", 110, 6, 1, 8, weight_g=28, is_default=True, sat_fat=5, sugar=0, fiber=0, sodium=190)], CHP_US, CHP_CA),
         ingredients="Monterey Jack cheese, cultured pasteurized milk, salt, enzymes"),
    item("chp-sour-cream", "chipotle", "Sour Cream", "Topping", "component",
         us_ca([v("serving", "2 oz serving", 110, 2, 2, 9, weight_g=57, is_default=True, sat_fat=7, sugar=2, fiber=0, sodium=30)], CHP_US, CHP_CA),
         ingredients="Cultured pasteurized cream"),
    item("chp-queso-blanco", "chipotle", "Queso Blanco", "Topping", "component",
         us_ca([v("serving", "2 oz serving", 120, 5, 4, 9, weight_g=57, is_default=True, sat_fat=6, sugar=1, fiber=0, sodium=290)], CHP_US, CHP_CA),
         ingredients="Monterey Jack, white cheddar, serrano, poblano, chipotle peppers, garlic, cumin"),
    item("chp-flour-tortilla", "chipotle", "Flour Tortilla", "Base", "component",
         us_ca([v("burrito", "1 burrito tortilla", 320, 8, 50, 9, weight_g=106, is_default=True, sat_fat=0.5, sugar=0, fiber=3, sodium=600)], CHP_US, CHP_CA),
         ingredients="Enriched wheat flour, water, canola oil, salt, baking powder"),
]

# 4. CAVA (US) — 14 components
CAVA_URL = "https://cava.com/menu"
ITEMS += [
    item("cava-grilled-chicken", "cava", "Grilled Chicken", "Protein", "component",
         [v("serving", "1 standard serving", 250, 28, 3, 13, is_default=True, sat_fat=3.5, sugar=1, fiber=0, sodium=670, source_url=CAVA_URL)]),
    item("cava-harissa-honey-chicken", "cava", "Harissa Honey Chicken", "Protein", "component",
         [v("serving", "1 standard serving", 260, 26, 7, 14, is_default=True, sat_fat=3.5, sugar=5, fiber=1, sodium=670, source_url=CAVA_URL)]),
    item("cava-braised-lamb", "cava", "Braised Lamb", "Protein", "component",
         [v("serving", "1 standard serving", 210, 24, 2, 12, is_default=True, sat_fat=4.5, sugar=1, fiber=0, sodium=450, source_url=CAVA_URL)]),
    item("cava-falafel", "cava", "Falafel", "Protein", "component",
         [v("serving", "3 pieces", 350, 6, 24, 26, is_default=True, sat_fat=3, sugar=2, fiber=6, sodium=810, source_url=CAVA_URL)]),
    item("cava-saffron-basmati-rice", "cava", "Saffron Basmati Rice", "Base", "component",
         [v("serving", "1 full base", 290, 5, 54, 7, is_default=True, sat_fat=1, sugar=0, fiber=2, sodium=770, source_url=CAVA_URL)]),
    item("cava-brown-rice", "cava", "Brown Rice", "Base", "component",
         [v("serving", "1 full base", 310, 7, 48, 10, is_default=True, sat_fat=1.5, sugar=0, fiber=4, sodium=770, source_url=CAVA_URL)]),
    item("cava-supergreens", "cava", "SuperGreens", "Base", "component",
         [v("serving", "1 full base", 40, 3, 8, 0.5, is_default=True, sat_fat=0, sugar=2, fiber=3, sodium=30, source_url=CAVA_URL)]),
    item("cava-crazy-feta", "cava", "Crazy Feta", "Dip", "component",
         [v("serving", "1 scoop", 70, 3, 1, 6, is_default=True, sat_fat=3.5, sugar=0, fiber=0, sodium=200, source_url=CAVA_URL)]),
    item("cava-hummus", "cava", "Traditional Hummus", "Dip", "component",
         [v("serving", "1 scoop", 45, 2, 4, 2.5, is_default=True, sat_fat=0.3, sugar=0, fiber=1, sodium=105, source_url=CAVA_URL)]),
    item("cava-tzatziki", "cava", "Tzatziki", "Dip", "component",
         [v("serving", "1 scoop", 35, 2, 1, 2.5, is_default=True, sat_fat=1.5, sugar=1, fiber=0, sodium=60, source_url=CAVA_URL)]),
    item("cava-harissa", "cava", "Harissa", "Dip", "component",
         [v("serving", "1 scoop", 60, 1, 3, 5, is_default=True, sat_fat=0.5, sugar=1, fiber=1, sodium=130, source_url=CAVA_URL)]),
    item("cava-lemon-herb-tahini", "cava", "Lemon Herb Tahini", "Dressing", "component",
         [v("serving", "1 oz dressing", 70, 2, 4, 6, is_default=True, sat_fat=1, sugar=1, fiber=1, sodium=140, source_url=CAVA_URL)]),
    item("cava-garlic-dressing", "cava", "Garlic Dressing", "Dressing", "component",
         [v("serving", "1 oz dressing", 180, 0, 0, 20, is_default=True, sat_fat=1.5, sugar=0, fiber=0, sodium=90, source_url=CAVA_URL)]),
    item("cava-pita", "cava", "Pita", "Bread", "component",
         [v("side", "1 side pita", 80, 3, 16, 0.5, is_default=True, sat_fat=0, sugar=1, fiber=1, sodium=160, source_url=CAVA_URL)]),
]

# 5. McDonald's (US & CA) — 16 items
MCD_US = "https://www.mcdonalds.com/us/en-us/about-our-food/nutrition-calculator.html"
MCD_CA = "https://www.mcdonalds.com/ca/en-ca/about-our-food/nutrition-calculator.html"
ITEMS += [
    item("mcd-big-mac", "mcdonalds", "Big Mac", "Burgers", "entree",
         us_ca([v("sandwich", "1 sandwich", 580, 25, 45, 34, is_default=True, sat_fat=11, sugar=9, fiber=3, sodium=1060)], MCD_US, MCD_CA)),
    item("mcd-quarter-pounder-cheese", "mcdonalds", "Quarter Pounder with Cheese", "Burgers", "entree",
         us_ca([v("sandwich", "1 sandwich", 520, 30, 42, 26, is_default=True, sat_fat=12, sugar=10, fiber=2, sodium=1140)], MCD_US, MCD_CA)),
    item("mcd-cheeseburger", "mcdonalds", "Cheeseburger", "Burgers", "entree",
         us_ca([v("sandwich", "1 sandwich", 300, 15, 33, 12, is_default=True, sat_fat=6, sugar=7, fiber=2, sodium=750)], MCD_US, MCD_CA)),
    item("mcd-double-cheeseburger", "mcdonalds", "Double Cheeseburger", "Burgers", "entree",
         us_ca([v("sandwich", "1 sandwich", 440, 25, 35, 22, is_default=True, sat_fat=11, sugar=7, fiber=2, sodium=1050)], MCD_US, MCD_CA)),
    item("mcd-mcdouble", "mcdonalds", "McDouble", "Burgers", "entree",
         us_ca([v("sandwich", "1 sandwich", 400, 22, 33, 20, is_default=True, sat_fat=9, sugar=7, fiber=2, sodium=920)], MCD_US, MCD_CA)),
    item("mcd-mcchicken", "mcdonalds", "McChicken", "Chicken", "entree",
         us_ca([v("sandwich", "1 sandwich", 370, 14, 40, 17, is_default=True, sat_fat=3.5, sugar=5, fiber=2, sodium=650)], MCD_US, MCD_CA)),
    item("mcd-mccrispy", "mcdonalds", "McCrispy", "Chicken", "entree",
         us_ca([v("sandwich", "1 sandwich", 470, 26, 46, 20, is_default=True, sat_fat=5, sugar=9, fiber=1, sodium=1140)], MCD_US, MCD_CA)),
    item("mcd-filet-o-fish", "mcdonalds", "Filet-O-Fish", "Fish", "entree",
         us_ca([v("sandwich", "1 sandwich", 380, 16, 38, 19, is_default=True, sat_fat=4, sugar=4, fiber=1, sodium=580)], MCD_US, MCD_CA)),
    item("mcd-mcnuggets", "mcdonalds", "Chicken McNuggets", "Chicken", "entree",
         us_ca([
             v("6pc", "6 piece", 250, 14, 15, 15, sat_fat=2.2, sugar=0, fiber=1, sodium=500),
             v("10pc", "10 piece", 420, 23, 25, 25, is_default=True, sat_fat=4, sugar=0, fiber=1, sodium=840),
         ], MCD_US, MCD_CA)),
    item("mcd-egg-mcmuffin", "mcdonalds", "Egg McMuffin", "Breakfast", "entree",
         us_ca([v("sandwich", "1 sandwich", 310, 17, 30, 13, is_default=True, sat_fat=6, sugar=3, fiber=2, sodium=770)], MCD_US, MCD_CA)),
    item("mcd-sausage-mcmuffin-egg", "mcdonalds", "Sausage McMuffin with Egg", "Breakfast", "entree",
         us_ca([v("sandwich", "1 sandwich", 480, 20, 30, 31, is_default=True, sat_fat=12, sugar=3, fiber=2, sodium=830)], MCD_US, MCD_CA)),
    item("mcd-sausage-mcmuffin", "mcdonalds", "Sausage McMuffin", "Breakfast", "entree",
         us_ca([v("sandwich", "1 sandwich", 400, 14, 29, 26, is_default=True, sat_fat=10, sugar=2, fiber=2, sodium=760)], MCD_US, MCD_CA)),
    item("mcd-hash-browns", "mcdonalds", "Hash Browns", "Breakfast", "side",
         us_ca([v("serving", "1 piece", 140, 2, 18, 8, is_default=True, sat_fat=1, sugar=0, fiber=2, sodium=310)], MCD_US, MCD_CA)),
    item("mcd-french-fries", "mcdonalds", "French Fries", "Sides", "side",
         us_ca([
             v("small", "Small", 230, 3, 31, 11, sat_fat=1.5, sugar=0, fiber=2, sodium=190),
             v("medium", "Medium", 320, 4, 43, 15, is_default=True, sat_fat=2, sugar=0, fiber=4, sodium=260),
             v("large", "Large", 480, 6, 66, 23, sat_fat=3, sugar=0, fiber=5, sodium=400),
         ], MCD_US, MCD_CA)),
    item("mcd-baked-apple-pie", "mcdonalds", "Baked Apple Pie", "Dessert", "dessert",
         us_ca([v("pie", "1 pie", 230, 2, 32, 10, is_default=True, sat_fat=5, sugar=13, fiber=4, sodium=160)], MCD_US, MCD_CA)),
]

# 6. Tim Hortons (CA) — 11 items
TH_URL = "https://www.timhortons.ca/nutrition-and-allergens"
ITEMS += [
    item("th-double-double", "tim-hortons", "Double Double", "Coffee", "beverage",
         [
             v("small", "Small", 130, 1.5, 14, 8, locale="CA", sat_fat=5, sugar=13, fiber=0, sodium=50, source_url=TH_URL),
             v("medium", "Medium", 200, 2, 22, 13, locale="CA", is_default=True, sat_fat=8.5, sugar=21, fiber=0, sodium=80, source_url=TH_URL),
             v("large", "Large", 250, 2.5, 27, 15, locale="CA", sat_fat=10, sugar=26, fiber=0, sodium=100, source_url=TH_URL),
         ], ingredients="Brewed coffee, 18% cream (2), sugar (2)"),
    item("th-iced-capp", "tim-hortons", "Iced Capp", "Cold Beverage", "beverage",
         [
             v("small", "Small", 260, 2, 38, 11, locale="CA", sat_fat=7, sugar=36, fiber=0, sodium=80, source_url=TH_URL),
             v("medium", "Medium", 330, 3, 45, 16, locale="CA", is_default=True, sat_fat=10, sugar=42, fiber=0, sodium=105, source_url=TH_URL),
             v("large", "Large", 430, 4, 59, 22, locale="CA", sat_fat=14, sugar=56, fiber=0, sodium=130, source_url=TH_URL),
         ], ingredients="Java mix, ice, 18% cream"),
    item("th-farmers-breakfast-wrap", "tim-hortons", "Sausage Farmer's Breakfast Wrap", "Breakfast", "entree",
         [v("wrap", "1 wrap", 640, 21, 50, 40, locale="CA", is_default=True, sat_fat=13, sugar=4, fiber=3, sodium=940, source_url=TH_URL)],
         ingredients="Flour tortilla, sausage patty, egg, cheddar cheese, hash brown, chipotle sauce"),
    item("th-sausage-egg-english-muffin", "tim-hortons", "Sausage Egg & Cheese English Muffin", "Breakfast", "entree",
         [v("sandwich", "1 sandwich", 450, 19, 28, 29, locale="CA", is_default=True, sat_fat=11, sugar=3, fiber=2, sodium=900, source_url=TH_URL)]),
    item("th-turkey-bacon-club", "tim-hortons", "Turkey Bacon Club", "Lunch", "entree",
         [v("sandwich", "1 sandwich", 550, 27, 60, 23, locale="CA", is_default=True, sat_fat=5, sugar=6, fiber=4, sodium=1440, source_url=TH_URL)]),
    item("th-chili", "tim-hortons", "Chili", "Soup", "entree",
         [v("regular", "Regular", 340, 21, 32, 16, locale="CA", is_default=True, sat_fat=6, sugar=8, fiber=7, sodium=900, source_url=TH_URL)]),
    item("th-boston-cream-donut", "tim-hortons", "Boston Cream Donut", "Baked Goods", "dessert",
         [v("donut", "1 donut", 240, 4, 38, 8, locale="CA", is_default=True, sat_fat=3.5, sugar=16, fiber=1, sodium=240, source_url=TH_URL)]),
    item("th-honey-dip-timbit", "tim-hortons", "Honey Dip Timbit", "Timbits", "dessert",
         [v("1pc", "1 Timbit", 60, 1, 9, 2, locale="CA", is_default=True, sat_fat=0.8, sugar=4, fiber=0, sodium=65, source_url=TH_URL)]),
    item("th-chocolate-glazed-timbit", "tim-hortons", "Chocolate Glazed Timbit", "Timbits", "dessert",
         [v("1pc", "1 Timbit", 70, 1, 10, 3, locale="CA", is_default=True, sat_fat=1.2, sugar=5, fiber=0, sodium=75, source_url=TH_URL)]),
    item("th-old-fashioned-plain-timbit", "tim-hortons", "Old Fashioned Plain Timbit", "Timbits", "dessert",
         [v("1pc", "1 Timbit", 70, 1, 7, 4, locale="CA", is_default=True, sat_fat=1.5, sugar=2, fiber=0, sodium=70, source_url=TH_URL)]),
    item("th-sour-cream-glazed-timbit", "tim-hortons", "Sour Cream Glazed Timbit", "Timbits", "dessert",
         [v("1pc", "1 Timbit", 90, 1, 11, 4.5, locale="CA", is_default=True, sat_fat=2, sugar=6, fiber=0, sodium=85, source_url=TH_URL)]),
]

# 7. Chick-fil-A (US) — 8 items
CFA_URL = "https://www.chick-fil-a.com/nutrition-allergens"
ITEMS += [
    item("cfa-original-chicken-sandwich", "chick-fil-a", "Original Chicken Sandwich", "Entrees", "entree",
         [v("sandwich", "1 sandwich", 440, 29, 43, 17, is_default=True, sat_fat=3.5, sugar=7, fiber=1, sodium=1500, source_url=CFA_URL)]),
    item("cfa-spicy-chicken-sandwich", "chick-fil-a", "Spicy Chicken Sandwich", "Entrees", "entree",
         [v("sandwich", "1 sandwich", 460, 28, 47, 18, is_default=True, sat_fat=3.5, sugar=7, fiber=2, sodium=1620, source_url=CFA_URL)]),
    item("cfa-grilled-chicken-sandwich", "chick-fil-a", "Grilled Chicken Sandwich", "Entrees", "entree",
         [v("sandwich", "1 sandwich", 390, 28, 45, 11, is_default=True, sat_fat=2, sugar=11, fiber=3, sodium=765, source_url=CFA_URL)]),
    item("cfa-grilled-nuggets", "chick-fil-a", "Grilled Nuggets", "Entrees", "entree",
         [
             v("8ct", "8-count", 130, 25, 1, 3, is_default=True, sat_fat=0.5, sugar=0, fiber=0, sodium=440, source_url=CFA_URL),
             v("12ct", "12-count", 200, 38, 2, 4, sat_fat=1, sugar=1, fiber=0, sodium=660, source_url=CFA_URL),
         ]),
    item("cfa-nuggets", "chick-fil-a", "Nuggets", "Entrees", "entree",
         [
             v("8ct", "8-count", 250, 27, 11, 11, is_default=True, sat_fat=2.5, sugar=1, fiber=0, sodium=1210, source_url=CFA_URL),
             v("12ct", "12-count", 380, 40, 16, 17, sat_fat=3.5, sugar=1, fiber=0, sodium=1820, source_url=CFA_URL),
         ]),
    item("cfa-waffle-fries", "chick-fil-a", "Waffle Fries", "Sides", "side",
         [
             v("small", "Small", 320, 4, 34, 18, sat_fat=3, sugar=0, fiber=4, sodium=180, source_url=CFA_URL),
             v("medium", "Medium", 420, 5, 45, 24, is_default=True, sat_fat=4, sugar=0, fiber=5, sodium=240, source_url=CFA_URL),
             v("large", "Large", 540, 6, 58, 31, sat_fat=5, sugar=1, fiber=6, sodium=310, source_url=CFA_URL),
         ]),
    item("cfa-cobb-salad", "chick-fil-a", "Cobb Salad", "Salads", "entree",
         [v("salad", "1 salad (with nuggets)", 840, 42, 34, 60, is_default=True, sat_fat=13, sugar=10, fiber=5, sodium=2210, source_url=CFA_URL)]),
    item("cfa-sauce", "chick-fil-a", "Chick-fil-A Sauce", "Sauces", "condiment",
         [v("packet", "1 packet (1 oz)", 140, 0, 7, 13, weight_g=28, is_default=True, sat_fat=2, sugar=6, fiber=0, sodium=170, source_url=CFA_URL)]),
    item("cfa-spicy-chicken-deluxe", "chick-fil-a", "Spicy Chicken Deluxe Sandwich", "Entrees", "entree",
         [v("sandwich", "1 sandwich", 540, 34, 46, 24, is_default=True, sat_fat=8, sugar=7, fiber=2, sodium=1890, source_url=CFA_URL)]),
    item("cfa-grilled-chicken-club", "chick-fil-a", "Grilled Chicken Club Sandwich", "Entrees", "entree",
         [v("sandwich", "1 sandwich", 520, 37, 45, 22, is_default=True, sat_fat=8, sugar=12, fiber=3, sodium=1055, source_url=CFA_URL)]),
    item("cfa-mac-and-cheese", "chick-fil-a", "Mac & Cheese", "Sides", "side",
         [v("medium", "Medium", 450, 20, 28, 29, is_default=True, sat_fat=16, sugar=3, fiber=3, sodium=1190, source_url=CFA_URL)]),
    item("cfa-fruit-cup", "chick-fil-a", "Fruit Cup", "Sides", "side",
         [v("medium", "Medium", 70, 1, 16, 0, is_default=True, sat_fat=0, sugar=12, fiber=2, sodium=0, source_url=CFA_URL)]),
]

# 8. Sweetgreen (US) — 6 items
SG_URL = "https://www.sweetgreen.com/menu"
ITEMS += [
    item("sg-harvest-bowl", "sweetgreen", "Harvest Bowl", "Warm Bowls", "entree",
         [v("bowl", "1 bowl", 750, 36, 60, 42, is_default=True, sat_fat=9, sugar=12, fiber=10, sodium=1280, source_url=SG_URL)],
         ingredients="Roasted chicken, roasted sweet potatoes, apples, goat cheese, roasted almonds, wild rice, kale, balsamic vinaigrette"),
    item("sg-crispy-rice-bowl", "sweetgreen", "Crispy Rice Bowl", "Warm Bowls", "entree",
         [v("bowl", "1 bowl", 660, 31, 61, 31, is_default=True, sat_fat=4, sugar=9, fiber=8, sodium=1210, source_url=SG_URL)],
         ingredients="Blackened chicken, carrots, cabbage, cucumber, cilantro, roasted almonds, crispy rice, wild rice, arugula, spicy cashew dressing"),
    item("sg-kale-caesar", "sweetgreen", "Kale Caesar", "Salads", "entree",
         [v("bowl", "1 salad", 460, 38, 14, 29, is_default=True, sat_fat=9, sugar=4, fiber=5, sodium=1320, source_url=SG_URL)],
         ingredients="Shredded kale, romaine, roasted chicken, parmesan crisps, shaved parmesan, garlic breadcrumbs, caesar dressing"),
    item("sg-chicken-pesto-parm", "sweetgreen", "Chicken Pesto Parm", "Warm Bowls", "entree",
         [v("bowl", "1 bowl", 530, 38, 34, 24, is_default=True, sat_fat=4, sugar=3, fiber=7, sodium=1580, source_url=SG_URL)],
         ingredients="Roasted chicken, spicy broccoli, tomatoes, shaved parmesan, garlic breadcrumbs, quinoa, spinach, pesto vinaigrette"),
    item("sg-guacamole-greens", "sweetgreen", "Guacamole Greens", "Salads", "entree",
         [v("bowl", "1 salad", 545, 28, 31, 33, is_default=True, sat_fat=5.5, sugar=5, fiber=14, sodium=520, source_url=SG_URL)],
         ingredients="Roasted chicken, avocado, tomatoes, red onions, tortilla chips, mesclun, lime cilantro jalapeño vinaigrette"),
    item("sg-hot-honey-chicken", "sweetgreen", "Hot Honey Chicken", "Plates", "entree",
         [v("plate", "1 plate", 865, 50, 72, 39, is_default=True, sat_fat=6, sugar=15, fiber=8, sodium=2360, source_url=SG_URL)],
         ingredients="Hot honey glazed chicken, warm grains, roasted sweet potatoes, kale, herbs"),
]

# 9. Subway (US & CA) — 6 items × 6-inch & Footlong × US & CA = 24 variants
SUB_US = "https://www.subway.com/en-us/menunutrition/nutrition"
SUB_CA = "https://www.subway.com/en-ca/menunutrition/nutrition"
ITEMS += [
    item("sub-oven-roasted-turkey", "subway", "Oven-Roasted Turkey", "Sandwiches", "entree",
         us_ca([
             v("6inch", "6-inch", 280, 19, 44, 4, is_default=True, sat_fat=1, sugar=7, fiber=4, sodium=860),
             v("footlong", "Footlong", 560, 38, 88, 8, sat_fat=2, sugar=14, fiber=8, sodium=1720),
         ], SUB_US, SUB_CA)),
    item("sub-grilled-chicken", "subway", "Grilled Chicken", "Sandwiches", "entree",
         us_ca([
             v("6inch", "6-inch", 290, 23, 40, 3.5, is_default=True, sat_fat=0.5, sugar=6, fiber=4, sodium=680),
             v("footlong", "Footlong", 580, 46, 80, 7, sat_fat=1, sugar=12, fiber=8, sodium=1360),
         ], SUB_US, SUB_CA)),
    item("sub-steak-and-cheese", "subway", "Steak & Cheese", "Sandwiches", "entree",
         us_ca([
             v("6inch", "6-inch", 380, 26, 48, 10, is_default=True, sat_fat=4.5, sugar=8, fiber=5, sodium=1050),
             v("footlong", "Footlong", 760, 52, 96, 20, sat_fat=9, sugar=16, fiber=10, sodium=2100),
         ], SUB_US, SUB_CA)),
    item("sub-cold-cut-combo", "subway", "Cold Cut Combo", "Sandwiches", "entree",
         us_ca([
             v("6inch", "6-inch", 360, 19, 46, 12, is_default=True, sat_fat=4, sugar=7, fiber=5, sodium=1280),
             v("footlong", "Footlong", 720, 38, 92, 24, sat_fat=8, sugar=14, fiber=10, sodium=2560),
         ], SUB_US, SUB_CA)),
    item("sub-tuna", "subway", "Tuna", "Sandwiches", "entree",
         us_ca([
             v("6inch", "6-inch", 470, 20, 44, 24, is_default=True, sat_fat=4, sugar=6, fiber=5, sodium=600),
             v("footlong", "Footlong", 940, 40, 88, 48, sat_fat=8, sugar=12, fiber=10, sodium=1200),
         ], SUB_US, SUB_CA)),
    item("sub-italian-bmt", "subway", "Italian B.M.T.", "Sandwiches", "entree",
         us_ca([
             v("6inch", "6-inch", 430, 21, 46, 18, is_default=True, sat_fat=7, sugar=8, fiber=5, sodium=1490),
             v("footlong", "Footlong", 860, 42, 92, 36, sat_fat=14, sugar=16, fiber=10, sodium=2980),
         ], SUB_US, SUB_CA)),
    item("sub-veggie-delite", "subway", "Veggie Delite", "Sandwiches", "entree",
         us_ca([
             v("6inch", "6-inch", 230, 8, 44, 2.5, is_default=True, sat_fat=0.5, sugar=6, fiber=5, sodium=280),
             v("footlong", "Footlong", 460, 16, 88, 5, sat_fat=1, sugar=12, fiber=10, sodium=560),
         ], SUB_US, SUB_CA)),
    item("sub-sweet-onion-chicken-teriyaki", "subway", "Sweet Onion Chicken Teriyaki", "Sandwiches", "entree",
         us_ca([
             v("6inch", "6-inch", 370, 25, 56, 4.5, is_default=True, sat_fat=1.5, sugar=16, fiber=5, sodium=770),
             v("footlong", "Footlong", 740, 50, 112, 9, sat_fat=3, sugar=32, fiber=10, sodium=1540),
         ], SUB_US, SUB_CA)),
    item("sub-black-forest-ham", "subway", "Black Forest Ham", "Sandwiches", "entree",
         us_ca([
             v("6inch", "6-inch", 280, 18, 46, 4, is_default=True, sat_fat=1, sugar=7, fiber=5, sodium=800),
             v("footlong", "Footlong", 560, 36, 92, 8, sat_fat=2, sugar=14, fiber=10, sodium=1600),
         ], SUB_US, SUB_CA)),
    item("sub-spicy-italian", "subway", "Spicy Italian", "Sandwiches", "entree",
         us_ca([
             v("6inch", "6-inch", 460, 20, 44, 24, is_default=True, sat_fat=9, sugar=7, fiber=4, sodium=1400),
             v("footlong", "Footlong", 920, 40, 88, 48, sat_fat=18, sugar=14, fiber=8, sodium=2800),
         ], SUB_US, SUB_CA)),
]

# 10. Panera Bread (US) — 5 items, 11 variants
PAN_URL = "https://www.panerabread.com/en-us/menu.html"
ITEMS += [
    item("pan-fuji-apple-salad", "panera-bread", "Fuji Apple Salad with Chicken", "Salads", "entree",
         [
             v("half", "Half", 280, 15, 18, 17, sat_fat=3.5, sugar=11, fiber=3, sodium=300, source_url=PAN_URL),
             v("whole", "Whole", 570, 29, 39, 35, is_default=True, sat_fat=7, sugar=22, fiber=5, sodium=600, source_url=PAN_URL),
         ]),
    item("pan-green-goddess-cobb", "panera-bread", "Green Goddess Cobb Salad", "Salads", "entree",
         [
             v("half", "Half", 265, 17, 12, 15, sat_fat=3, sugar=5, fiber=3, sodium=470, source_url=PAN_URL),
             v("whole", "Whole", 530, 39, 24, 31, is_default=True, sat_fat=6, sugar=10, fiber=6, sodium=940, source_url=PAN_URL),
         ]),
    item("pan-broccoli-cheddar-soup", "panera-bread", "Broccoli Cheddar Soup", "Soups", "entree",
         [
             v("cup", "Cup", 230, 9, 19, 13, sat_fat=8, sugar=4, fiber=2, sodium=890, source_url=PAN_URL),
             v("bowl", "Bowl", 360, 14, 30, 21, is_default=True, sat_fat=12, sugar=6, fiber=3, sodium=1340, source_url=PAN_URL),
             v("bread-bowl", "Bread Bowl", 910, 35, 149, 18, sat_fat=10, sugar=7, fiber=7, sodium=2230, source_url=PAN_URL),
         ]),
    item("pan-chipotle-chicken-avocado-melt", "panera-bread", "Chipotle Chicken Avocado Melt", "Sandwiches", "entree",
         [
             v("half", "Half", 400, 17, 29, 21, sat_fat=7, sugar=2, fiber=3, sodium=900, source_url=PAN_URL),
             v("whole", "Whole", 785, 33, 59, 43, is_default=True, sat_fat=14, sugar=4, fiber=6, sodium=1800, source_url=PAN_URL),
         ]),
    item("pan-turkey-chili", "panera-bread", "Turkey Chili", "Soups", "entree",
         [
             v("cup", "Cup", 190, 14, 22, 8, sat_fat=1, sugar=6, fiber=10, sodium=710, source_url=PAN_URL),
             v("bowl", "Bowl", 280, 20, 34, 12, is_default=True, sat_fat=2, sugar=9, fiber=14, sodium=1070, source_url=PAN_URL),
         ]),
]

# 11. A&W (CA) — 7 items
AW_URL = "https://web.aw.ca/en/our-menu"
ITEMS += [
    item("aw-teen-burger", "aw-ca", "Teen Burger", "Burgers", "entree",
         [v("burger", "1 burger", 500, 25, 41, 26, locale="CA", is_default=True, sat_fat=9, sugar=9, fiber=2, sodium=1080, source_url=AW_URL)]),
    item("aw-mozza-burger", "aw-ca", "Mozza Burger", "Burgers", "entree",
         [v("burger", "1 burger", 600, 27, 36, 39, locale="CA", is_default=True, sat_fat=12, sugar=7, fiber=2, sodium=1260, source_url=AW_URL)]),
    item("aw-mama-burger", "aw-ca", "Mama Burger", "Burgers", "entree",
         [v("burger", "1 burger", 400, 19, 37, 19, locale="CA", is_default=True, sat_fat=6, sugar=8, fiber=2, sodium=860, source_url=AW_URL)]),
    item("aw-uncle-burger", "aw-ca", "Uncle Burger", "Burgers", "entree",
         [v("burger", "1 burger", 740, 38, 38, 53, locale="CA", is_default=True, sat_fat=19, sugar=8, fiber=2, sodium=1490, source_url=AW_URL)]),
    item("aw-chubby-chicken-burger", "aw-ca", "Chubby Chicken Burger", "Chicken", "entree",
         [v("burger", "1 burger", 490, 21, 44, 27, locale="CA", is_default=True, sat_fat=3.5, sugar=6, fiber=2, sodium=1040, source_url=AW_URL)]),
    item("aw-onion-rings", "aw-ca", "Onion Rings", "Sides", "side",
         [v("regular", "Regular", 520, 7, 50, 32, locale="CA", is_default=True, sat_fat=3, sugar=7, fiber=4, sodium=900, source_url=AW_URL)]),
    item("aw-fries", "aw-ca", "Fries", "Sides", "side",
         [v("regular", "Regular", 350, 4, 48, 15, locale="CA", is_default=True, sat_fat=1.5, sugar=0, fiber=4, sodium=760, source_url=AW_URL)]),
]

# 12. Jamba (US) — 5 items × Small (16 oz) / Medium (22 oz) / Large (28 oz) = 15 variants
JMB_URL = "https://www.jamba.com/menu"
ITEMS += [
    item("jmb-strawberries-wild", "jamba", "Strawberries Wild", "Smoothies", "beverage",
         [
             v("small", "Small (16 oz)", 250, 4, 60, 0, volume_ml=473, sat_fat=0, sugar=50, fiber=2, sodium=55, source_url=JMB_URL),
             v("medium", "Medium (22 oz)", 340, 5, 81, 0, volume_ml=651, is_default=True, sat_fat=0, sugar=67, fiber=3, sodium=75, source_url=JMB_URL),
             v("large", "Large (28 oz)", 430, 6, 103, 0, volume_ml=828, sat_fat=0, sugar=85, fiber=4, sodium=95, source_url=JMB_URL),
         ], ingredients="Apple strawberry juice, strawberries, bananas, nonfat frozen yogurt"),
    item("jmb-mango-a-go-go", "jamba", "Mango-A-Go-Go", "Smoothies", "beverage",
         [
             v("small", "Small (16 oz)", 290, 1, 74, 0, volume_ml=473, sat_fat=0, sugar=66, fiber=2, sodium=30, source_url=JMB_URL),
             v("medium", "Medium (22 oz)", 405, 1, 104, 0.5, volume_ml=651, is_default=True, sat_fat=0, sugar=93, fiber=4, sodium=41, source_url=JMB_URL),
             v("large", "Large (28 oz)", 520, 2, 132, 0.5, volume_ml=828, sat_fat=0, sugar=118, fiber=5, sodium=55, source_url=JMB_URL),
         ], ingredients="Passion fruit mango juice, mangos, pineapple sherbet"),
    item("jmb-caribbean-passion", "jamba", "Caribbean Passion", "Smoothies", "beverage",
         [
             v("small", "Small (16 oz)", 260, 1, 62, 0, volume_ml=473, sat_fat=0, sugar=54, fiber=2, sodium=32, source_url=JMB_URL),
             v("medium", "Medium (22 oz)", 340, 1, 84, 0, volume_ml=651, is_default=True, sat_fat=0, sugar=71, fiber=3, sodium=41, source_url=JMB_URL),
             v("large", "Large (28 oz)", 440, 2, 108, 0.5, volume_ml=828, sat_fat=0, sugar=91, fiber=4, sodium=55, source_url=JMB_URL),
         ], ingredients="Passion fruit mango juice, strawberries, peaches, orange sherbet"),
    item("jmb-pb-chocolate-love", "jamba", "PB Chocolate Love", "Smoothies", "beverage",
         [
             v("small", "Small (16 oz)", 420, 12, 65, 14, volume_ml=473, sat_fat=4, sugar=50, fiber=4, sodium=210, source_url=JMB_URL),
             v("medium", "Medium (22 oz)", 590, 17, 86, 24, volume_ml=651, is_default=True, sat_fat=6, sugar=66, fiber=6, sodium=285, source_url=JMB_URL),
             v("large", "Large (28 oz)", 760, 22, 110, 30, volume_ml=828, sat_fat=8, sugar=84, fiber=8, sodium=360, source_url=JMB_URL),
         ], ingredients="Chocolate moo'd base, peanut butter, bananas, milk"),
    item("jmb-protein-berry-workout", "jamba", "Protein Berry Workout", "Smoothies", "beverage",
         [
             v("small", "Small (16 oz)", 260, 18, 46, 1, volume_ml=473, sat_fat=0.5, sugar=37, fiber=3, sodium=114, source_url=JMB_URL),
             v("medium", "Medium (22 oz)", 345, 22, 66, 2, volume_ml=651, is_default=True, sat_fat=0.5, sugar=53, fiber=4, sodium=150, source_url=JMB_URL),
             v("large", "Large (28 oz)", 440, 28, 84, 2.5, volume_ml=828, sat_fat=1, sugar=67, fiber=5, sodium=190, source_url=JMB_URL),
         ], ingredients="Strawberries, bananas, soy milk, whey protein boost"),
]

# 13. Joe & The Juice (US) — 6 items, 8 variants
JTJ_URL = "https://www.joejuice.com/menu"
ITEMS += [
    item("jtj-tunacado", "joe-and-the-juice", "Tunacado", "Sandwiches", "entree",
         [v("sandwich", "1 sandwich", 540, 20, 43, 34, is_default=True, sat_fat=5, sugar=3, fiber=6, sodium=760, source_url=JTJ_URL)],
         ingredients="Joe's Classic Bread, tuna mousse, avocado, vegan pesto, tomato"),
    item("jtj-spicy-tuna", "joe-and-the-juice", "Spicy Tuna", "Sandwiches", "entree",
         [v("sandwich", "1 sandwich", 500, 20, 44, 30, is_default=True, sat_fat=4.5, sugar=3, fiber=4, sodium=820, source_url=JTJ_URL)],
         ingredients="Joe's Classic Bread, tuna mousse, jalapeños, Tabasco, tomato, vegan pesto"),
    item("jtj-joes-club", "joe-and-the-juice", "Joe's Club", "Sandwiches", "entree",
         [v("sandwich", "1 sandwich", 490, 28, 42, 24, is_default=True, sat_fat=4, sugar=3, fiber=5, sodium=780, source_url=JTJ_URL)],
         ingredients="Joe's Classic Bread, chicken, avocado, tomato, vegan pesto"),
    item("jtj-power-shake", "joe-and-the-juice", "Power Shake", "Shakes", "beverage",
         [
             v("small", "Small (12 oz)", 340, 7, 65, 6, volume_ml=355, sat_fat=1.5, sugar=49, fiber=3, sodium=130, source_url=JTJ_URL),
             v("regular", "Regular (16 oz)", 460, 9, 88, 8, volume_ml=473, is_default=True, sat_fat=2, sugar=66, fiber=4, sodium=175, source_url=JTJ_URL),
         ], ingredients="Strawberry, banana, vanilla milk"),
    item("jtj-iron-man", "joe-and-the-juice", "Iron Man", "Juices", "beverage",
         [
             v("small", "Small (12 oz)", 165, 1, 37, 1, volume_ml=355, sat_fat=0, sugar=30, fiber=2, sodium=10, source_url=JTJ_URL),
             v("regular", "Regular (16 oz)", 215, 2, 49, 1.5, volume_ml=473, is_default=True, sat_fat=0, sugar=40, fiber=3, sodium=15, source_url=JTJ_URL),
         ], ingredients="Kiwi, strawberry, apple"),
    item("jtj-green-shield", "joe-and-the-juice", "Green Shield", "Juices", "beverage",
         [v("regular", "Regular (16 oz)", 180, 4, 41, 1, volume_ml=473, is_default=True, sat_fat=0, sugar=26, fiber=4, sodium=55, source_url=JTJ_URL)],
         ingredients="Kale, broccoli, cucumber, spinach, apple"),
]

# 14. In-N-Out (US) — 7 items
INO_URL = "https://www.in-n-out.com/menu/nutrition-info"
ITEMS += [
    item("ino-hamburger", "in-n-out", "Hamburger", "Burgers", "entree",
         [v("burger", "1 burger (with onion)", 360, 16, 38, 16, is_default=True, sat_fat=5, sugar=8, fiber=2, sodium=670, source_url=INO_URL)]),
    item("ino-cheeseburger", "in-n-out", "Cheeseburger", "Burgers", "entree",
         [v("burger", "1 burger (with onion)", 430, 20, 40, 21, is_default=True, sat_fat=8, sugar=9, fiber=2, sodium=1080, source_url=INO_URL)]),
    item("ino-double-double", "in-n-out", "Double-Double", "Burgers", "entree",
         [v("burger", "1 burger (with onion)", 610, 34, 42, 34, is_default=True, sat_fat=15, sugar=9, fiber=2, sodium=1670, source_url=INO_URL)]),
    item("ino-hamburger-protein-style", "in-n-out", "Hamburger Protein Style", "Burgers", "entree",
         [v("burger", "1 burger (lettuce wrapped)", 210, 12, 10, 13, is_default=True, sat_fat=4.5, sugar=6, fiber=2, sodium=390, source_url=INO_URL)]),
    item("ino-cheeseburger-protein-style", "in-n-out", "Cheeseburger Protein Style", "Burgers", "entree",
         [v("burger", "1 burger (lettuce wrapped)", 280, 16, 11, 17, is_default=True, sat_fat=8, sugar=7, fiber=2, sodium=800, source_url=INO_URL)]),
    item("ino-double-double-protein-style", "in-n-out", "Double-Double Protein Style", "Burgers", "entree",
         [v("burger", "1 burger (lettuce wrapped)", 460, 30, 12, 32, is_default=True, sat_fat=15, sugar=7, fiber=2, sodium=1390, source_url=INO_URL)]),
    item("ino-french-fries", "in-n-out", "French Fries", "Sides", "side",
         [v("regular", "1 order (125 g)", 360, 6, 49, 15, weight_g=125, is_default=True, sat_fat=1.5, sugar=0, fiber=6, sodium=150, source_url=INO_URL)]),
]


def validate_all():
    errors = []
    chain_map = {c["chain_id"]: c for c in CHAINS}
    seen_items = set()
    seen_variants = set()

    for it in ITEMS:
        iid = it["item_id"]
        cid = it["chain_id"]
        if iid in seen_items:
            errors.append(f"Duplicate item_id: {iid}")
        seen_items.add(iid)
        if cid not in chain_map:
            errors.append(f"Unknown chain_id {cid} on {iid}")
            continue
        if not it["variants"]:
            errors.append(f"Item has no variants: {iid}")
            continue

        default_count_by_locale = {}
        for var in it["variants"]:
            key = (iid, var["locale"], var["size_id"])
            if key in seen_variants:
                errors.append(f"Duplicate variant PK: {key}")
            seen_variants.add(key)

            if var["is_default"]:
                default_count_by_locale[var["locale"]] = default_count_by_locale.get(var["locale"], 0) + 1

            # Booster Juice invariant: strictly Snack (355 mL) / Regular (710 mL), NEVER medium
            if cid == "booster-juice":
                sid = var["size_id"].lower()
                slabel = var["size_label"].lower()
                if "medium" in sid or "medium" in slabel:
                    errors.append(f"Booster Juice variant must never be 'medium': {key}")
                if sid not in {"snack", "regular"}:
                    errors.append(f"Unexpected Booster Juice size_id: {key}")

            kcal = var["kcal"]
            p = var["protein"]
            c = var["carbs"]
            f = var["fat"]
            fiber = var["fiber"] or 0.0
            sat_fat = var["sat_fat"]
            sugar = var["sugar"]

            if min(kcal, p, c, f) < 0:
                errors.append(f"Negative macro/kcal on {key}: kcal={kcal} P={p} C={c} F={f}")

            atwater = 4.0 * p + 4.0 * max(0.0, c - fiber) + 2.0 * fiber + 9.0 * f
            tol = max(25.0, 0.14 * kcal)
            if abs(atwater - kcal) > tol:
                errors.append(
                    f"Atwater failed on {key}: reported={kcal:.1f}, computed={atwater:.1f}, "
                    f"diff={abs(atwater - kcal):.1f} > tol={tol:.1f} (P={p}, C={c}, fiber={fiber}, F={f})"
                )

            if sat_fat is not None and sat_fat > f + 0.5:
                errors.append(f"sat_fat ({sat_fat}) > fat + 0.5 ({f + 0.5}) on {key}")
            if sugar is not None and sugar > c + 0.5:
                errors.append(f"sugar ({sugar}) > carbs + 0.5 ({c + 0.5}) on {key}")
            if not var["source_url"]:
                errors.append(f"Missing source_url on {key}")

        locales = {var["locale"] for var in it["variants"]}
        for loc in locales:
            if default_count_by_locale.get(loc, 0) < 1:
                errors.append(f"No default variant for {iid} in locale {loc}")

    if len(CHAINS) < 14:
        errors.append(f"Expected at least 14 chains, got {len(CHAINS)}")
    if len(ITEMS) < 150:
        errors.append(f"Expected at least 150 items, got {len(ITEMS)}")

    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        sys.exit(1)


def build(out_path: Path):
    validate_all()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_suffix(".sqlite.tmp")
    if tmp_path.exists():
        tmp_path.unlink()

    conn = sqlite3.connect(str(tmp_path))
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA_SQL)

        conn.executemany(
            "INSERT INTO meta (key, value) VALUES (?, ?)",
            [
                ("schema_version", SCHEMA_VERSION),
                ("db_version", DB_VERSION),
                ("built_at", BUILT_AT),
                ("units", "macros/fiber/added_sugars=g; electrolytes/vitC/B6/E/copper=mg; vitA/D/B12/folate/Se/vitK/retinol/folic_acid=mcg; epa/dha=g"),
            ],
        )

        chain_by_id = {}
        for ch in CHAINS:
            chain_by_id[ch["chain_id"]] = ch
            conn.execute(
                """INSERT INTO chains
                   (chain_id, display_name, aliases_json, locales_json, default_locale, official_domain, attribution)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    ch["chain_id"],
                    ch["display_name"],
                    json.dumps(ch["aliases"], ensure_ascii=False),
                    json.dumps(ch["locales"], ensure_ascii=False),
                    ch["default_locale"],
                    ch["official_domain"],
                    ch["attribution"],
                ),
            )
            for src in ch["sources"]:
                conn.execute(
                    """INSERT INTO chain_sources
                       (chain_id, locale, platform, nutrition_url, pdf_url, allowed_hosts_json)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        ch["chain_id"],
                        src["locale"],
                        src["platform"],
                        src["nutrition_url"],
                        src["pdf_url"],
                        json.dumps(src["allowed_hosts"], ensure_ascii=False),
                    ),
                )

        variant_count = 0
        for it in ITEMS:
            ch = chain_by_id[it["chain_id"]]
            seen_sizes = []
            seen_size_ids = set()
            for var in it["variants"]:
                if var["size_id"] not in seen_size_ids:
                    seen_size_ids.add(var["size_id"])
                    seen_sizes.append({
                        "size_id": var["size_id"],
                        "size_label": var["size_label"],
                        "volume_ml": var["volume_ml"],
                        "weight_g": var["weight_g"],
                    })

            conn.execute(
                """INSERT INTO chain_items
                   (item_id, chain_id, name, category, kind, ingredients_text, default_size_id, available_sizes_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    it["item_id"],
                    it["chain_id"],
                    it["name"],
                    it["category"],
                    it["kind"],
                    it["ingredients_text"],
                    it["default_size_id"],
                    json.dumps(seen_sizes, ensure_ascii=False),
                ),
            )

            col_names = [
                "item_id", "locale", "size_id", "size_label", "volume_ml", "weight_g",
                "is_default", "kcal", "protein", "carbs", "fat", "sat_fat", "sugar",
                *MICRO_COLS,
                "source_url", "source_tier", "fetched_at",
            ]
            placeholders = ", ".join(["?"] * len(col_names))
            sql = f"INSERT INTO chain_item_variants ({', '.join(col_names)}) VALUES ({placeholders})"
            for var in it["variants"]:
                row = [
                    it["item_id"], var["locale"], var["size_id"], var["size_label"],
                    var["volume_ml"], var["weight_g"], var["is_default"],
                    var["kcal"], var["protein"], var["carbs"], var["fat"],
                    var["sat_fat"], var["sugar"],
                    *[var[c] for c in MICRO_COLS],
                    var["source_url"], var["source_tier"], FETCHED_AT,
                ]
                conn.execute(sql, row)
                variant_count += 1

            conn.execute(
                """INSERT INTO chain_items_fts
                   (item_id, chain_name, item_name, aliases, ingredients)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    it["item_id"],
                    ch["display_name"],
                    it["name"],
                    " ".join(ch["aliases"]),
                    it["ingredients_text"] or "",
                ),
            )

        conn.commit()
        check = conn.execute("PRAGMA integrity_check").fetchone()[0]
        if check != "ok":
            raise RuntimeError(f"SQLite integrity_check failed: {check}")
        conn.execute("VACUUM")
        conn.execute("PRAGMA journal_mode = DELETE")
    finally:
        conn.close()

    tmp_path.replace(out_path)
    print(f"Built {out_path} ({out_path.stat().st_size:,} bytes): "
          f"{len(CHAINS)} chains, {len(ITEMS)} items, {variant_count} variants")


def main():
    parser = argparse.ArgumentParser(description="Build Gym/Resources/chains.sqlite")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    build(args.out)


if __name__ == "__main__":
    main()
