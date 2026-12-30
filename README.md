# latris-examples

The example models behind the [latris.app](https://latris.app) gallery: small
but carefully built models across health, environment, policy, security, business,
engineering and development — one per strength of [latris](https://github.com/Shannon-Bengtson/latris).

Each model is a folder under `models/` that can be rebuilt from scratch:

```
models/<slug>/
  model.yaml   # manifest: title, domain, formalisms, question, story/report/explorer config
  spec.yaml    # the substrate: context, factors, links, sources (real citations)
  build.py     # python build.py <project-root> — parameters, evidence checks, analyses
```

`tools/build_all.py` runs every model end to end — build, analyses, interpretation —
then renders three self-contained artifacts per model with the app's
`latris_present`: the hosted report page, the interactive explorer, and the
scrollytelling story. It writes them to `dist/<slug>/` plus a `dist/gallery.json`
index that latris.app/examples/ renders, and copies `site/index.html` (a redirect
to that page, for old gallery links) to `dist/index.html`.

## The library

`tools/build_library.py` builds latris.app/library/: every textbook model the
pinned latris ships (its replications, `latris.operations.library`), each
started as a project the way `latris init --from` starts one. For each it
renders the report and the explorer (no story) into `dist-library/<id>/`, and
writes `dist-library/library.json`: each model's source, its checks (the
original's value, what Latris computed, where in the source, and who has
compared it with the source) and its pages. The models themselves live in
latris, not here: a new replication there is in the library at the next
rebuild. A latris from before the library has none, and the script writes
nothing.

## Running locally

```bash
pip install -r requirements.txt
pip install -e ../latris-app          # for the rendered artifacts (private repo)
pip install "latris[data]==$(sed -n -E 's/^latris\[quant\]==(.*)$/\1/p' requirements.txt)"  # air-quality-dag runs a recipe (#46)
python tools/build_all.py             # every live model
python tools/build_all.py --models sepsis-bn --keep-work
python tools/build_library.py              # the library, into dist-library/
python tools/build_library.py --models asia sir-epidemic
```

Stories are AI-written (plan → approve → write, with grounding checks). Without a
provider key, or with `--no-stories`, the story step is skipped:

```bash
export GEMINI_API_KEY=...             # or another provider latris supports
```

Models marked `status: draft` in their manifest are skipped unless `--include-drafts`.

## CI: built on every pull request, published from `main`

The build is `.github/workflows/gallery.yml`, a reusable workflow; only a call with
`publish: true` writes the stories (they are AI-written and cost money) and publishes.

- **A push to `main`** (or a run by hand on `main`): `build-gallery.yml` rebuilds the
  gallery and the library, with stories, then commits the artifacts to `latris-site`
  under `examples/gallery/`, and the library's under `library/models/`, which GitHub
  Pages deploys.
- **A pull request**: `build-gallery.yml` builds the same way with `--no-stories` and
  publishes nothing; the run keeps what it built as its `gallery` artifact. A pull
  request from a fork has no secrets, so it builds and checks the models but renders
  no pages.
- **A latris release**: `.github/workflows/latris-release.yml` opens a pull request
  that bumps `requirements.txt` (branch `latris-<version>`), builds that branch
  without publishing, and sets the result on the pull request as the `gallery / build`
  status (a pull request a workflow opens starts no other workflow). Merging it
  rebuilds and publishes. How it's started, run by hand and set up:
  [latris's CLAUDE.md → "The four repos and a release"](https://github.com/Shannon-Bengtson/latris/blob/main/CLAUDE.md#the-four-repos-and-a-release).

Every build compares the latris that the app commit in `latris-app-ref.txt` pins
(its `backend-version.txt`) with `requirements.txt`, and warns when they differ: the
pages are then rendered by code tested against another latris. That's expected on a
release pull request; bump the ref once the app is re-pinned.

Secrets:

- `GEMINI_API_KEY` — story generation (publishing builds only)
- `GALLERY_PAT` — a fine-grained token with read on `latris-app` (to install
  `latris_present` at the commit pinned in `latris-app-ref.txt`, and read its latris
  pin; bump that ref when the report, explorer or story pages change; the build keeps
  the latris version from `requirements.txt` whichever version that app commit pins)
  and read/write on `latris-site` (to publish)

## Public content check

`tools/check_public_content.py` scans a change for terms on a private list (server addresses,
names, figures) that a public repository must not carry; `.github/workflows/public-content.yml`
runs it on every pull request with the list from the `PUBLIC_CONTENT_DENYLIST` secret. Without
the list it passes and says so. See CLAUDE.md, "This repo is public".

## The models

| Slug | Domain | Formalism | Question |
|---|---|---|---|
| `sepsis-bn` | Health | Bayesian network | How likely is a deteriorating ward patient to develop sepsis? |
| `river-cld` | Environment | Causal loop diagram | What's driving this river's poor condition, and where would restoration money do the most good? |
| `fisheries-sd` | Environment | System dynamics | Can the fishery stay sustainable under current quotas? |
| `air-quality-dag` | Environment / health | DAG + effect estimation, from data prepared by a recipe | How much do traffic restrictions improve respiratory health? |
| `policy-fcm` | Policy | Fuzzy cognitive map | What does an EV subsidy do to the regional transport system? |
| `hospital-mcda` | Public sector | MCDA | Which site should the new hospital go on? |
| `intrusion-ach` | Security | Analysis of competing hypotheses | What explains the unusual activity on the network? |
| `launch-dt` | Business | Decision tree | Launch, license, or do nothing? |
| `screening-markov` | Health economics | Markov cohort | Is a screening programme worth its cost? |
| `mentoring-toc` | Development | Theory of change + process tracing | Does the mentoring programme raise school completion? |
| `cooling-ft` | Engineering | Fault tree + Monte Carlo | How likely is a loss of cooling, and what drives it? |
| `basin-plan-argmap` | Environment / policy | Argument map | What does each side's case on the 2026 Murray–Darling Basin Plan Review's direction rest on, and where do the two sides actually disagree? |

Numbers in these models are illustrative; the sources are real and cited so the
evidence machinery (attachments, checks, contested links) shows in the reports.

`river-cld` is also the worked example latris.app's own pages point to (the
home page's hero figure, the Examples page and For reviewers), so those pages
follow this model. Every link that needs a source has one checked against it:
the checks are recorded as made by an AI, each with a quote from the extract
kept in `spec.yaml` (the passages read on each page). Keep it that way: a new
link needs a source whose text you have read, an extract and a check. Its
findings are left as drafts, because approving a finding is for a person.

`air-quality-dag` is the model whose numbers come from data prepared in
Latris. Its `build.py` writes the area-level extract (synthetic, from a fixed
seed, so no data is kept in git: the build makes the bytes each time) and
registers it as a dataset; a recipe of three steps, each a template Latris
ships, turns it into the table the estimates read (the extract's column codes
named as the factors they measure, the zone's "inside"/"outside" made 1 and 0,
that column made a number); each factor is bound to its column of the recipe's
output; and the templates' own tests are run. In the built project,
`latris data trace <factor>` follows each factor back through the steps to the
dataset; the report page, rendered by the app commit `latris-app-ref.txt` pins,
shows the steps' tests but not yet the bindings or that trace. Running a recipe
needs latris's `data` extra (pandas and pyarrow), which `requirements.txt`
doesn't ask for, and nothing else the build installs brings pyarrow: until
[#46](https://github.com/Shannon-Bengtson/latris-examples/issues/46) is settled,
install the extra yourself to build this model.

`basin-plan-argmap` is the one model about a real, current public decision, and
it has no illustrative numbers: every claim is a position one of the parties
has published, and every claim and every link is cited to a public primary
document and checked against a quote from the extract kept in `spec.yaml`, the
same way. A link's quote shows the passage it is drawn from; that one claim
supports or attacks another is in places the map's own reading of that passage,
and the model's confidence assessment names the links that rest on it (keep
that list in step with the links). It lays out
both cases and recommends neither: where one side's document replies to the
other's point the two claims attack each other, so the map's result is
"undecided". Keep it that way: a new claim needs a primary document whose text
you have read (no news report as the only source), an extract and a check; a
claim whose quote can't be confirmed is left out, not paraphrased; and no claim
is accepted or rejected.
