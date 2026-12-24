"""Build the Basin Plan Review 2026 argument map.

Applies spec.yaml (context, the claims, the links between them and how each
bears, sources, assumptions, decisions and findings), records the source
checks, evaluates the map and writes the interpretation.

Every claim and every link cites a public primary document and is checked
against it. The checks are recorded as made by an AI, each with a quote that
Latris looks up in the extract kept in spec.yaml (the passages that were read,
word for word), so a quote that isn't in its source stops the build. Findings
are left as drafts, and no claim is accepted or rejected: approving a finding
or ruling on a premise is for a person.

The map lays out both cases and recommends neither. Where one side's document
replies to the other's point, the objection and the reply attack each other,
so the map's result is "undecided": that describes the dispute, not its merits.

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
latris("project", "choose", "argument_map", "--rationale",
       "The question is what each side's case rests on and where the two disagree, not which "
       "is right. An argument map shows each claim, what supports it and what is set against "
       "it, each traced to the document that says it.")

# ── The claims (labels as in spec.yaml) ──────────────────────────────
DIRECTION = "Meet the remaining risks with non-volumetric measures, not more water recovery"
EFFECTIVE = "Non-volumetric measures are the most effective response"
UNTARGETED = "More water recovery would be untargeted and less cost-effective"
IMPACTS = "Water recovery has hit small irrigation communities hardest"
PACKAGE = "The package can deliver the outcomes without more recovery to 2036"
LOW_FLOWS = "More held water is not the most effective answer to low flows after dry spells"
OUTCOMES = "Outcomes, not volumes, are the measure of the Plan"
CHANGE_LAW = "Change the law to allow non-volumetric responses"
ENFORCEABLE = "Agreed responses would be enforceable through water resource plans"
REVIEW_TARGETS = "South Australia's targets need review as the climate changes"
NSW = "Buybacks harm regional communities (NSW Government)"
LAW_REQUIRES = "The law requires the shortfall to be met by water recovery"
SHORTFALL = "The approach leaves up to 265 GL short of the 2012 flow targets"
NO_SUBSTITUTE = "Better use of existing water is no substitute for recovery"
DOWNGRADING = "Reviewing South Australia's flow targets is a downgrading"
EXPOSED = "South Australia's river communities are the most exposed"
NOT_DELIVERED = "The shortfall comes from New South Wales and Victoria not delivering"
LIFEBLOOD = "Communities depend on the Plan being completed in full (Lifeblood Alliance)"

REVIEW = "mdba2026review"        # Basin Plan Review Report
SUMMARY = "mdba2026summary"      # its executive summary
HEARD = "mdba2026heard"          # the consultation report
RELEASE = "sa2026release"        # South Australia's media release, 9 December 2026
SUBMISSION = "sa2026submission"  # South Australia's submission, May 2026


# ── Source checks (quotes copied from the extracts in spec.yaml) ─────
def check(target: str, key: str, quote: str, rationale: str) -> None:
    latris("evidence", "check", target, "description", key, "supports", "--by", "ai",
           "--quote", quote, "--rationale", rationale)


def link(premise: str, claim: str) -> str:
    return f"{premise} -> {claim}"


# The claims: each is checked against the document that makes it.
check(DIRECTION, REVIEW,
      "The Authority is not recommending SDL change or any additional water recovery as the "
      "response to the SDL assessments at this time.",
      "The Review states its direction: no change to the limits and no further recovery now.")
check(EFFECTIVE, REVIEW,
      "The SDL assessments have found that non-volumetric responses are the most effective "
      "actions to address the environmental risks and challenges identified.",
      "The Authority reports this as what its assessments of the diversion limits found.")
check(UNTARGETED, REVIEW,
      "water recovery would be a non-targeted and less cost-effective approach to addressing "
      "the specific risks identified in the SDL assessments",
      "The Authority's stated view of what further recovery would achieve.")
check(IMPACTS, REVIEW,
      "Water recovery has especially impacted smaller irrigation dependent communities.",
      "The Review's foreword says so in these words.")
check(PACKAGE, SUMMARY,
      "they will support the environmental outcomes needed to meet the ESLT, without requiring "
      "further water recovery over the period to 2036",
      "The Authority's forecast, conditional on governments implementing the recommended responses.")
check(LOW_FLOWS, REVIEW,
      "further water recovery and additional held environmental water is not the most effective "
      "way to address these risks to low flows and resumption of flows",
      "The Review says more held water is not the most effective answer to low flows after dry periods.")
check(OUTCOMES, REVIEW,
      "the focus on water recovery and volumes has at times overshadowed the environmental "
      "outcomes that water for the environment seeks to achieve",
      "The Review's foreword puts outcomes ahead of volumes as what matters.")
check(CHANGE_LAW, SUMMARY,
      "Amend the Water Act and Basin Plan to explicitly allow for non-volumetric responses",
      "The Review's headline recommendation 10.")
check(ENFORCEABLE, SUMMARY,
      "The Authority proposes that the agreed responses form part of the WRPs, providing an "
      "enforceable mechanism for their delivery and SDL compliance.",
      "The Authority proposes putting the agreed responses in water resource plans (WRPs).")
check(REVIEW_TARGETS, SUMMARY,
      "should review the South Australian Murray objectives and outcomes ahead of the next "
      "Review of the Basin Plan in 2036",
      "The Review's recommendation 9.")
check(NSW, HEARD,
      "The NSW Government does not support water buybacks to meet Basin Plan water recovery "
      "targets because of their economic and social impacts on regional NSW communities",
      "The New South Wales Government's submission, quoted in the consultation report.")
check(LAW_REQUIRES, RELEASE,
      "Rather than recommend that this shortfall be addressed by water recovery as required by law",
      "South Australia says the law requires the shortfall to be met by recovering water.")
check(SHORTFALL, RELEASE,
      "leaving a shortfall of up to 265 GL against the original flow targets agreed in 2012",
      "South Australia's statement of what the approach leaves undone.")
check(NO_SUBSTITUTE, SUBMISSION,
      "However, none of these actions are a substitute for water recovery.",
      "South Australia's submission, after listing better coordination, planning and protection "
      "of existing environmental water.")
check(DOWNGRADING, RELEASE,
      "in reality, a ‘downgrading’ ‒ of South Australia’s River Murray flow targets over the next decade",
      "South Australia's reading of the proposed review of its flow targets.")
check(DOWNGRADING, SUBMISSION,
      "the South Australian Government believes it is premature to consider",
      "In May 2026 South Australia called adjusting the outcomes for the Coorong, Lower Lakes "
      "and Murray Mouth premature.")
check(EXPOSED, RELEASE,
      "who remain most vulnerable to a return of drought conditions and a changing climate",
      "South Australia says its River Murray communities remain the most vulnerable.")
check(NOT_DELIVERED, RELEASE,
      "the direct result of failures by the New South Wales and Victorian Governments to deliver "
      "on major water projects in their states",
      "South Australia's account of the cause of the shortfall.")
check(LIFEBLOOD, HEARD,
      "The viability of Basin communities depends on completing implementation of the Basin Plan "
      "as intended, in full if not on time",
      "The Lifeblood Alliance's submission, quoted in the consultation report.")

# The Authority's reasons for the direction.
check(link(EFFECTIVE, DIRECTION), REVIEW,
      "The SDL assessments have found that non-volumetric responses are the most effective "
      "actions ... The Authority is not recommending SDL change or any additional water recovery",
      "The Review moves from what its assessments found most effective to not recommending recovery.")
check(link(UNTARGETED, DIRECTION), REVIEW,
      "and in some cases would not materially address the identified risks. The Authority is "
      "not recommending SDL change or any additional water recovery",
      "The Review goes straight from this view of recovery to not recommending it.")
check(link(IMPACTS, DIRECTION), REVIEW,
      "Additional water recovery may be necessary in the future, but at this stage of "
      "implementation the Authority considers that the immediate priority should be the other "
      "elements of the Plan.",
      "The foreword sets the next decade's priority after describing the effects of recovery; "
      "that the effects are a reason for the priority is this map's reading of the foreword.")
check(link(PACKAGE, DIRECTION), SUMMARY,
      "without requiring further water recovery over the period to 2036",
      "The Authority says the package makes further recovery unnecessary for the outcomes to 2036.")
check(link(OUTCOMES, DIRECTION), REVIEW,
      "This emphasises the need to concentrate on environmental outcomes rather than water volumes.",
      "The Review argues from outcomes over volumes when it compares its responses with recovery.")
check(link(NSW, DIRECTION), HEARD,
      "there is significant potential to make better use of the existing portfolio of environmental water",
      "New South Wales opposes buybacks and points to better use of the water already held.")
check(link(LOW_FLOWS, EFFECTIVE), REVIEW,
      "The assessments show that further water recovery and additional held environmental water "
      "is not the most effective way",
      "The low-flow risk is one of the assessed risks behind the finding.")
check(link(ENFORCEABLE, PACKAGE), SUMMARY,
      "providing an enforceable mechanism for their delivery and SDL compliance",
      "The forecast is conditional on delivery; this is the mechanism proposed to secure it.")

# The objections to the direction.
check(link(LAW_REQUIRES, DIRECTION), RELEASE,
      "the Authority is instead pushing for legislative work-arounds",
      "South Australia objects that the direction replaces what the law requires.")
check(link(SHORTFALL, DIRECTION), RELEASE,
      "promoting an approach that threatens to undermine the progress made to date by leaving a shortfall",
      "South Australia objects that the approach undermines progress by leaving the shortfall.")
check(link(DOWNGRADING, DIRECTION), RELEASE,
      "The Authority’s potential rollback is completely unacceptable",
      "South Australia rejects the direction, of which the review of its targets is part.")
check(link(LIFEBLOOD, DIRECTION), HEARD,
      "We also heard some support for water recovery to continue, and for original Basin Plan "
      "targets to be met.",
      "The consultation report presents this submission as support for recovery to continue.")
check(link(EXPOSED, DOWNGRADING), RELEASE,
      "betrays South Australia’s River Murray communities, who remain most vulnerable",
      "South Australia ties its objection to its communities' exposure.")
check(link(NOT_DELIVERED, SHORTFALL), RELEASE,
      "A 265 GL shortfall would be around half the volume of Sydney Harbour and the direct "
      "result of failures",
      "South Australia gives this as where the shortfall comes from.")

# Where the documents meet: each objection and the reply to it.
check(link(NO_SUBSTITUTE, PACKAGE), SUBMISSION,
      "none of these actions are a substitute for water recovery",
      "South Australia's submission denies that such measures can stand in for recovery.")
check(link(PACKAGE, NO_SUBSTITUTE), SUMMARY,
      "If these recommended responses are implemented by Basin governments, the Authority "
      "considers that they will support the environmental outcomes needed to meet the ESLT",
      "The Authority's forecast is that the measures can support the outcomes.")
check(link(LAW_REQUIRES, CHANGE_LAW), RELEASE,
      "instead pushing for legislative work-arounds along with a ‘review’",
      "South Australia calls the proposed changes to the law work-arounds.")
check(link(CHANGE_LAW, LAW_REQUIRES), SUMMARY,
      "While water recovery would be consistent with the Water Act and Basin Plan in responding "
      "to the SDLAM shortfall, the Authority’s recommendations should be considered as part of "
      "a pragmatic and implementable response",
      "The Authority accepts recovery fits the present law and proposes its recommendations "
      "as the response.")
check(link(SHORTFALL, OUTCOMES), RELEASE,
      "against the original flow targets agreed in 2012",
      "South Australia measures the approach against the flow targets agreed in 2012.")
check(link(OUTCOMES, SHORTFALL), REVIEW,
      "Although necessary, the focus on water recovery and volumes has at times overshadowed "
      "the environmental outcomes",
      "The Authority says a focus on volumes has overshadowed outcomes. Its draft determination "
      "gives the same 265 GL figure.")
check(link(DOWNGRADING, REVIEW_TARGETS), RELEASE,
      "a ‘review’ ‒ in reality, a ‘downgrading’",
      "South Australia says the review would lower its targets.")
check(link(REVIEW_TARGETS, DOWNGRADING), REVIEW,
      "These amendments will be particularly important for setting future objectives and "
      "outcomes for the South Australian Murray unit.",
      "The Authority presents the review as setting objectives under a changing climate.")
check(link(LIFEBLOOD, NSW), HEARD,
      "to reverse the over-allocation of water resources and to halt the decline of Basin ecosystems",
      "The Lifeblood Alliance says communities need the Plan completed, the opposite of the "
      "New South Wales position.")
check(link(NSW, LIFEBLOOD), HEARD,
      "because of their economic and social impacts on regional NSW communities",
      "New South Wales says buybacks harm regional communities, the opposite of the Lifeblood "
      "Alliance's position.")

latris("check", "structure", "--type", "argument_map")

# ── The evaluation (recorded for the report) ─────────────────────────
latris("argument", "analyse")

# ── Interpretation (written by AI, against the claims as they now stand) ──
latris("interpret", "initialise")
latris("interpret", "refresh-claims")


def prose(section: str, text: str) -> None:
    latris("interpret", "set-prose", section, " ".join(text.split()), "--by", "ai")


prose("answer_to_question", """
    The Authority's case rests on four things it reports or forecasts and one it values. It
    reports that measures other than water recovery are the most effective response to the
    risks its assessments found, that more recovery would be untargeted and less
    cost-effective, and that recovery has hit small irrigation communities hardest. It
    forecasts that its package can support the environmental outcomes without more recovery
    to 2036. And it holds that the Plan should be judged by outcomes, not volumes. South
    Australia's case rests on the law as it stands, which it says requires the 265 GL shortfall
    to be met by recovering water; on the flow targets agreed in 2012; on its view that better
    use of existing water is no substitute for recovery; and on reading the proposed review of
    its targets as a downgrading. The two sides agree on more than the exchange suggests: the
    265 GL figure, that recovery would fit the present law, and that a changing climate adds
    pressure at the end of the river. They disagree on one question of fact, whether other
    measures can do what recovery would, and on two of value: what the Plan is measured by,
    and whether the law should change. The map does not say which case is stronger.""")
prose("key_findings", """
    Four findings are recorded, all as drafts until a person approves them. The two sides agree
    on the size of the shortfall, on recovery being consistent with the present law, and on
    climate pressure on the lower Murray. One disagreement is of fact: whether measures other
    than recovery can deliver the outcomes. Two are of value: outcomes against the 2012 flow
    targets as the measure of the Plan, and whether the law should be changed. And one
    recommendation is read two ways: the Authority presents the review of South Australia's
    Murray objectives as setting them for a changing climate, and South Australia reads it as
    lowering them.""")
prose("implications", """
    The map recommends nothing. For a reader following the decision, it shows what to look for
    in what comes next. Evidence about whether rule changes, relaxed constraints and targeted
    works deliver the outcomes bears on the one disagreement of fact. The other disagreements
    would remain even if that were settled, because they are about what the Plan should be
    measured by and whether the law should change; those are choices for governments. What the
    review of South Australia's objectives would do is not yet known, and each side's reading
    of it is a forecast.""")
prose("structural_summary", """
    Eighteen claims and twenty-four links. The conclusion is the Review's direction: meet the
    remaining risks with non-volumetric measures, not more water recovery. Six reasons support
    it, five from the Authority's Review and one from the New South Wales Government's
    submission; two further claims support those reasons. Four objections attack it, three
    from the South Australian Government and one from the Lifeblood Alliance's submission; two
    further claims support those objections. Five pairs of claims attack each other: each is
    an objection and the reply the other side's document gives. Because neither claim in a pair
    defeats the other, the evaluation leaves both undecided, and the conclusion with them.
    Claims that nothing in the map argues against are shown as standing; that means only that
    this map sets nothing against them.""")
prose("sensitivity", """
    The result is qualitative and follows from how the pairs are drawn. If any one of the four
    objections to the direction were taken to defeat its reply, the conclusion would be
    defeated; if all four replies were taken to defeat their objections, it would stand. The
    map takes neither step, because doing so would be ruling between the two sides. The
    evaluation counts one reason as much as another and does not weigh how strong each is.""")
prose("confidence_assessment", """
    Every claim and every link cites a public primary document and has been checked against a
    quoted passage of it, by an AI; the report shows each quote. A check says that the document
    states the claim, not that the claim is true. A person has not yet reviewed the checks, the
    wording of the claims, or the labelling of each disagreement as one of fact or of value.
    The claims are positions the parties have published. How one claim bears on another is in
    places the map's own reading: three links rest on it. One is that the effects of recovery
    on communities are a reason for the Review's priority. The other two set the New South
    Wales Government's and the Lifeblood Alliance's submissions against each other; neither
    submission mentions the other. South Australia's submission and the two quoted submissions
    predate the Review. No finding has been approved by a person.""")
prose("open_questions", """
    Would the recommended measures deliver the environmental outcomes without further water
    recovery, and would governments carry them out? What would the review of South Australia's
    Murray objectives change? How will the Australian Government respond to the shortfall? What
    do the other Basin governments, First Nations and scientific bodies say about the final
    Review? Their responses are not in this map.""")
prose("assumptions_limitations", """
    Each side's claims are stated as its own documents state them; the map does not test them
    against the science. It covers the exchange over water recovery only, not the Review's
    other recommendations. It has two voices in full, the Authority and the South Australian
    Government, and two submissions as quoted in the Authority's consultation report. The
    Minister's media release of 9 December 2026 could not be retrieved when the map was built,
    so no claim rests on it. The evaluation's result, undecided, follows from setting each
    objection against its reply; it is not a finding about the merits.""")
prose("evidence_gaps", """
    There is no source here from the Australian Government, the other Basin states in their
    own documents, First Nations organisations or scientific bodies responding to the final
    Review. South Australia's fullest argument is its May 2026 submission, written before the
    Review's recommendations. The Authority's forecast that the package can deliver the
    outcomes is cited to the Review itself; the assessments behind it are not examined.""")
prose("evidence_coverage", """
    All eighteen claims and all twenty-four links cite one of five public documents: the Basin
    Plan Review Report and its executive summary, the Authority's report on what it heard in
    consultation, the South Australian Government's media release of 9 December 2026, and its
    May 2026 submission. Each citation has been checked against a quoted passage kept with the
    source. No news report is used.""")
