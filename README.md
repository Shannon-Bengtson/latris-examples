# latris-examples

The example models behind the [latris.app](https://latris.app) gallery: ten small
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

## Running locally

```bash
pip install -r requirements.txt
pip install -e ../latris-app          # for the rendered artifacts (private repo)
python tools/build_all.py             # every live model
python tools/build_all.py --models sepsis-bn --keep-work
```

Stories are AI-written (plan → approve → write, with grounding checks). Without a
provider key the story step is skipped:

```bash
export GEMINI_API_KEY=...             # or another provider latris supports
```

Models marked `status: draft` in their manifest are skipped unless `--include-drafts`.

## CI (auto-publish)

`.github/workflows/build-gallery.yml` rebuilds the gallery on every push to `main`
(or by hand), then commits the artifacts
to `latris-site` under `examples/gallery/`, which GitHub Pages deploys. Secrets:

- `GEMINI_API_KEY` — story generation
- `GALLERY_PAT` — a fine-grained token with read on `latris-app` (to install
  `latris_present` at the commit pinned in `latris-app-ref.txt`; bump that when the
  report, explorer or story pages change) and read/write on `latris-site` (to publish)

After a latris release, `.github/workflows/latris-release.yml` opens a pull request
that bumps `requirements.txt` (branch `latris-<version>`); merging it rebuilds the
gallery. latris's Publish workflow starts it with a `latris-released`
`repository_dispatch` once PyPI serves the version; to run it by hand:
`gh workflow run latris-release.yml -f version=0.21.0`. It needs Settings → Actions →
General → "Allow GitHub Actions to create and approve pull requests".

## The models

| Slug | Domain | Formalism | Question |
|---|---|---|---|
| `sepsis-bn` | Health | Bayesian network | How likely is a deteriorating ward patient to develop sepsis? |
| `fisheries-sd` | Environment | System dynamics | Can the fishery stay sustainable under current quotas? |
| `air-quality-dag` | Environment / health | DAG + effect estimation | How much do traffic restrictions improve respiratory health? |
| `policy-fcm` | Policy | Fuzzy cognitive map | What does an EV subsidy do to the regional transport system? |
| `hospital-mcda` | Public sector | MCDA | Which site should the new hospital go on? |
| `intrusion-ach` | Security | Analysis of competing hypotheses | What explains the unusual activity on the network? |
| `launch-dt` | Business | Decision tree | Launch, license, or do nothing? |
| `screening-markov` | Health economics | Markov cohort | Is a screening programme worth its cost? |
| `mentoring-toc` | Development | Theory of change + process tracing | Does the mentoring programme raise school completion? |
| `cooling-ft` | Engineering | Fault tree + Monte Carlo | How likely is a loss of cooling, and what drives it? |

Numbers in these models are illustrative; the sources are real and cited so the
evidence machinery (attachments, checks, contested links) shows in the reports.
