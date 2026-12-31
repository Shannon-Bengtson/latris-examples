"""Build the Traffic restrictions and respiratory health example model.

Applies spec.yaml (substrate, context, sources), generates a synthetic
area-level extract with a known causal structure (restrictions cut
emissions; deprivation confounds zone placement), registers it, prepares it
with a recipe of three template steps and binds each factor to its column of
the recipe's output, then runs the showcase analyses on that output: the
backdoor adjustment set the DAG demands, a testable d-separation
implication, and adjusted effect estimates beside the naive unadjusted
association.

Usage: python build.py <project-root>
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
HERE = Path(__file__).resolve().parent


def latris(*args: str, input: str | None = None) -> None:
    print("$ latris", " ".join(args))
    subprocess.run(["latris", *args], cwd=ROOT, input=input, text=True, check=True)


spec = (HERE / "spec.yaml").read_text(encoding="utf-8")
latris("build", "--spec", "-", input=spec)
latris("project", "select-models", "dag")
latris("project", "choose", "dag", "--rationale",
       "The evidence is observational, so the fight is over confounding: the DAG says "
       "exactly what must be adjusted before any number is believed.")

# ── A synthetic area-level dataset with a known structure ────────────
# 400 areas. Restrictions cut emissions by 18 units; pollution raises
# admissions. Zone placement tracks deprivation — the confounder the
# naive before/after comparison trips over.
import numpy as np

rng = np.random.RandomState(42)
n = 400
deprivation = rng.normal(50, 15, n).clip(5, 95)
p_zone = 1 / (1 + np.exp(-(deprivation - 45) / 8))
restrictions = (rng.uniform(size=n) < p_zone).astype(int)
smoking = 12 + 0.25 * deprivation + rng.normal(0, 3, n)
weather = rng.normal(50, 10, n).clip(10, 90)
emissions = 60 - 18 * restrictions + rng.normal(0, 6, n)
pollution = 0.6 * emissions + 0.5 * weather + rng.normal(0, 4, n)
admissions = (30 + 0.35 * pollution + 0.12 * deprivation
              + 0.5 * smoking + 0.08 * weather + rng.normal(0, 3, n))

# The file as an area-level extract arrives: short column codes, one row per
# area, and the zone written as text. It is generated here, at build time, so
# no data is kept in git; the recipe below turns it into the table the
# estimate reads.
RAW_COLUMNS = {                      # the extract's code -> the factor it measures
    "area": None,
    "imd_score": "Socioeconomic deprivation",
    "lez": "Traffic restrictions",
    "smoking_pct": "Smoking prevalence",
    "weather_idx": "Weather and season",
    "emissions_idx": "Vehicle emissions",
    "pollution_idx": "Air pollution",
    "resp_admissions": "Respiratory hospital admissions",
}
csv_path = ROOT / "admissions.csv"
with csv_path.open("w", encoding="utf-8") as fh:
    fh.write(",".join(RAW_COLUMNS) + "\n")
    for i, row in enumerate(zip(deprivation, restrictions, smoking, weather,
                                emissions, pollution, admissions), start=1):
        zone = "inside" if row[1] else "outside"
        values = [f"{v:.3f}" for v in row]
        values[1] = zone
        fh.write(",".join([f"A{i:03d}", *values]) + "\n")

latris("data", "add", str(csv_path), "--name", "admissions",
       "--description", "Weekly respiratory admissions per 100k across 400 areas, with the "
                        "confounders the DAG names, as an area-level extract with short column "
                        "codes. Synthetic illustration for the gallery, generated with a fixed "
                        "seed by build.py.")

# ── The recipe: from the extract to the table the estimate reads ─────
# Three steps, each a template Latris ships (copied into the project with
# its tests), then each factor bound to the column that measures it, so the
# report can trace every number back to the extract.
RECIPE = "area-table"
latris("data", "recipe", "new", RECIPE)
latris("data", "recipe", "add-dataset", RECIPE, "admissions")
names = {code: (factor or "Area") for code, factor in RAW_COLUMNS.items()}
latris("data", "step", "add", RECIPE, "name_columns", "--template", "rename_columns",
       "--input", "table=admissions", "--set", "names=" + json.dumps(names), "--key", "Area",
       "--rationale", "The extract's short codes become the names of the factors each column "
                      "measures, so the table reads like the model.")
latris("data", "step", "add", RECIPE, "code_zone", "--template", "replace_values",
       "--input", "table=name_columns",
       "--set", "column=Traffic restrictions",
       "--set", 'replacements={"inside": 1, "outside": 0}', "--key", "Area",
       "--rationale", "The extract says whether an area is inside the low-emission zone in "
                      "words; the estimate needs it as 1 (inside) or 0 (outside).")
latris("data", "step", "add", RECIPE, "zone_as_number", "--template", "cast_column",
       "--input", "table=code_zone",
       "--set", "column=Traffic restrictions", "--set", "to=decimal", "--key", "Area",
       "--rationale", "After the words are replaced the column still holds them as text; "
                      "this makes it a number, like every other column.")
latris("data", "recipe", "output", RECIPE, "zone_as_number")
latris("data", "run", RECIPE)
TABLE = f"{RECIPE}/zone_as_number"
for factor in RAW_COLUMNS.values():
    if factor:
        latris("data", "bind", factor, TABLE, "--column", factor)

latris("assumption", "add", "Every common cause of zone placement and admissions is in the DAG "
       "and measured in the data.",
       "--rationale", "This is the exchangeability assumption the adjusted estimate rests on; "
                      "an unmeasured confounder would bias it.",
       "--target", "Traffic restrictions")

# ── Evidence checks (verbatim support from the stored extracts) ──────
latris("evidence", "check", "Air pollution -> Respiratory hospital admissions",
       "description", "who2021", "supports",
       "--rationale", "The 2021 guidelines tighten PM2.5 and NO2 limits on evidence linking "
                      "exposure to respiratory outcomes — the link the estimate sizes.")
latris("evidence", "check", "Vehicle emissions -> Air pollution", "description", "hei2010",
       "supports", "--rationale", "The HEI review ties traffic emissions to roadside "
                                  "concentrations, with exposure assessment the main uncertainty.")

# ── The showcase analyses (recorded for the report) ──────────────────
# What must we adjust for? The DAG answers before any regression runs.
latris("analyse", "adjustment-sets", "Traffic restrictions",
       "Respiratory hospital admissions")

# A testable implication: smoking has no path to zone placement except
# through a collider, so the DAG says they are independent.
latris("analyse", "d-sep", "Smoking prevalence", "Traffic restrictions")

# The headline: the adjusted effect against the naive unadjusted association.
latris("analyse", "estimate", "Traffic restrictions",
       "Respiratory hospital admissions", "--dataset", TABLE)
# Second cut: the pollution dose-response, adjusted as the DAG requires
# (weather confounds this one; deprivation does not).
latris("analyse", "estimate", "Air pollution",
       "Respiratory hospital admissions", "--dataset", TABLE)

latris("finding", "add",
       "Adjusted for deprivation — the backdoor the DAG demands — the zone's effect is "
       "several fewer weekly admissions per 100k; the unadjusted comparison hides most of it.",
       "--category", "inference", "--target", "Traffic restrictions",
       "--detail", "Zone placement tracks deprivation and deprivation drives admissions, so the "
                   "raw contrast credits the zone with areas' underlying risk. Adjusting for "
                   "deprivation recovers the effect operating through emissions and pollution.")
latris("finding", "add",
       "The bias lives on one open backdoor: zone placement tracks deprivation, and "
       "deprivation drives admissions.",
       "--category", "structure", "--target", "Socioeconomic deprivation",
       "--detail", "adjustment-sets names exactly {Socioeconomic deprivation}; smoking and "
                   "weather improve precision but are not confounders here.")
latris("finding", "add",
       "The estimate is causal only under the DAG — an unmeasured common cause of placement "
       "and admissions would still bias it.",
       "--category", "diagnostics", "--target", "Traffic restrictions",
       "--detail", "That is the assumption logged against the model; the DAG makes it explicit "
                   "so the committee can attack it directly.")

# The tests each template brought with it, run on the project's copies of the
# steps (and the check that every recorded result comes out the same again),
# so the trace of each factor says its steps' tests passed.
latris("test", "run")
