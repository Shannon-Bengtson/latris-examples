"""Build the river-health causal loop diagram.

Applies spec.yaml (context, factors, signed links, sources, assumptions,
decisions, the open challenge and the findings), lists the feedback loops,
then records the source checks and writes the interpretation.

The source checks are recorded as made by an AI, each with a quote that
Latris looks up in the extract kept in spec.yaml. Two sources have an
extract (the passages that were read); the other two are cited without one,
so their citations stay "not yet checked" in the report. Findings are left
as drafts: approving one is for a person.

Usage: python build.py <project-root>
"""

from __future__ import annotations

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
latris("project", "choose", "cld", "--why",
       "The board's question is about what drives what, and whether the river can hold itself "
       "in a poor state. A loop map shows the feedback without needing numbers the sources don't give.")

latris("analyse", "loops")


# ── Source checks (quotes copied from the extracts in spec.yaml) ─────
def check(link: str, key: str, quote: str, rationale: str) -> None:
    latris("evidence", "check", link, "polarity", key, "supports", "--by", "ai",
           "--quote", quote, "--rationale", rationale)


check("Blue-green algal blooms -> Turbidity", "qld2023",
      "Turbid waters are high in suspended sediments, algae and coloured dissolved organic matter "
      "which absorb and scatter light, clouding visibility",
      "Algae in the water column are named as one of the things that make water turbid.")
check("Turbidity -> Blue-green algal blooms", "qld2023",
      "can shift a wetland to have turbid, nutrient rich water, which then favours phytoplankton",
      "Turbid, nutrient-rich water favours phytoplankton, and feedbacks hold the turbid state.")
check("Riparian vegetation cover -> Turbidity", "hu2023",
      "riparian herbaceous vegetation buffer strips had a significant reduction effect on TSS",
      "Vegetated buffer strips cut total suspended solids in runoff, in an indoor experiment.")
check("Riparian vegetation cover -> Nutrient loads", "hu2023",
      "significantly reduce pollutants more than bare soil, especially in reducing TSS and TN pollutants",
      "Vegetated buffer strips cut total nitrogen in runoff compared with bare soil, in an indoor experiment.")

# ── Interpretation (written by AI, against the claims as they now stand) ──
latris("interpret", "initialise")
latris("interpret", "refresh-claims")


def prose(section: str, text: str) -> None:
    latris("interpret", "set-prose", section, " ".join(text.split()), "--by", "ai")


prose("answer_to_question", """
    The model points at nutrient loads as the pressure to act on first. They drive the algal
    blooms, the blooms cut dissolved oxygen when they decompose, and low oxygen is what kills
    fish. The catch is the loop: blooms cloud the water, and turbid, nutrient-rich water favours
    more blooms, so the river can hold itself in a poor state. Riparian vegetation is the one
    lever that acts on both paths at once, with fewer nutrients and less sediment. The caveat
    sits on that lever: the supporting study found that buffers work in an indoor experiment,
    and says their real-world effectiveness is greatly influenced by natural conditions. So the
    model supports a monitored pilot reach, not a whole-of-catchment planting programme on day
    one.""")
prose("key_findings", """
    Four findings are recorded. Structure: every path from the controllable pressures to river
    health runs through the water column, so no lever touches the outcome directly. Dynamics:
    one reinforcing loop, blooms to turbidity and back, sustains itself once established.
    Inference: the oxygen path is the one that kills fish. Recommendation: riparian
    revegetation is the only lever on both pressure paths, to be trialled at reach scale
    because its catchment-scale effectiveness is challenged. All four are drafts until a
    person approves them.""")
prose("implications", """
    For the board: prioritise nutrient management, because nutrient loads feed the
    self-reinforcing bloom loop, and trial riparian revegetation on a monitored reach rather
    than at scale, since its effectiveness is the model's challenged link. For the next pass of
    the model: put numbers on the two paths, and test the loop against flow and temperature
    data before committing whole-of-catchment spend.""")
prose("structural_summary", """
    Seven factors and nine links, organised around one outcome: river health. Two pressures are
    controllable, nutrient loads and the loss of riparian vegetation cover. The harm reaches the
    outcome through three states of the water: algal blooms, dissolved oxygen and turbidity.
    There is one reinforcing loop: blooms cloud the water, and turbid, nutrient-rich water
    favours more blooms. Everything else is a one-way chain from pressures to outcome.""")
prose("sensitivity", """
    This is a qualitative model, so no numerical sensitivity analysis has been run. The outcome
    leans most on the nutrient-loads path, which feeds the reinforcing bloom loop. The riparian
    path carries the model's open challenge, so conclusions that rest on it are less certain
    than the rest.""")
prose("confidence_assessment", """
    The two links of the bloom-turbidity loop and the two riparian links have each been checked
    against a quoted passage of their source, by an AI. The links from nutrients to blooms, from
    blooms to dissolved oxygen, and from oxygen and turbidity to fish are cited to the State of
    the Environment report and a NSW DPI fact sheet, and those citations have not yet been
    checked against the sources' text. One link is challenged: the catchment-scale effect of
    riparian planting on nutrient loads. No finding has been approved by a person. The model
    claims directions only; the size of every effect is unknown.""")
prose("open_questions", """
    Where does restoration money do the most good: riparian planting, nutrient management, or
    both? Is the riparian evidence strong enough to act on at catchment scale, given the open
    challenge? How strong is the bloom-turbidity loop under this river's flow regime, and what
    would a planted reach deliver, and by when?""")
prose("assumptions_limitations", """
    The model claims directions, not sizes or timings, so it cannot say what a planting
    programme would deliver by when. Native fish stand in for ecological condition as a whole.
    Flow, temperature and groundwater are context, not modelled. The river and the board are
    invented for this example; the sources are real.""")
prose("evidence_gaps", """
    Flow regime, water temperature and groundwater sit outside the model because no source in
    the set documents their effect sizes. Nothing yet says how far dissolved oxygen falls per
    unit of bloom, or what a planted buffer removes under this catchment's conditions. Five
    citations on links, and one on a factor, are still to be checked against their sources.""")
prose("evidence_coverage", """
    Eight of the nine links cite at least one of four public sources: the national State of the
    Environment report, a NSW DPI fact sheet, the Queensland Government's WetlandInfo, and a
    peer-reviewed study of riparian buffer strips. The ninth, native fish as the indicator of
    river health, is true by definition and needs no source. Four links have a citation checked
    against a quoted passage; the report marks the rest as not yet checked.""")
