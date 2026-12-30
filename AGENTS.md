# Working in this repo

Static HTML/CSS/JS, deployed from the repo root by GitHub Pages as it is.

**`index.html` is generated. Never edit it.** Its words are in
`content/site.toml`, the facts it shares with the CV (tools, degrees, links) in
`cv/cv.toml`, its markup in `content/home.html.j2`. Edit those, run `make site`,
commit both. CI fails when they disagree. The case studies in `projects/` and
`404.html` are plain HTML, edited directly.

Read [README.md](README.md) first — the ground rules live there, not here.
This file only covers what an agent gets wrong that a human reading the README
would not.

## The one rule that matters

**Every figure on this site is a claim about a real system, and a reader can
check it.** Re-read it from the artefact — `target/manifest.json`, a seed's row
count, a warehouse query — and never carry one over from memory or from an
earlier draft in the same session. A number that was right last month is the
most convincing way to be wrong.

Job titles: Carlos chose (27 Sep 2026) to show the RESRG role by its function,
"Data & Analytics Engineer", on the site and the CV; the official title (Digital
Transformation Specialist) is one he raises himself in interviews, and the
site's summary line ("a digital-transformation remit that became a data one")
keeps it honest. Don't swap in any other title. The internship had no official
title and is described by its function.

## Claims that would be false

The Job Market Intelligence case study is close enough to several true things
that the false version reads fine. It is a *portfolio*, so being caught once
costs more than the claim ever earned:

| Do not write | Because |
|---|---|
| A hosted Prefect worker or work pool | Both pipelines are Prefect Cloud deployments that own their schedule and run history, but the compute is an hourly GitHub Actions runner that asks Cloud whether a run is due — the free tier has no hybrid pools. Say that, not "runs on Prefect infrastructure". |
| Docker, Kubernetes, containers | None are used. |
| Any classifier accuracy figure | There is no labelled evaluation set. "Labelling in progress" is not a way around this. |
| "Netherlands-focused" | Spain is the largest market in the corpus. |
| "Complete market coverage" | It is partial. State the share; do not round it up or drop it. |
| "Secure" or "hardened" text-to-SQL | It is guard-railed, which is a weaker and honest word. |

For Power Market Lens:

| Do not write | Because |
|---|---|
| That the battery is real, or trades | It is simulated: 1 MW / 2 MWh, planned and scored on real prices. |
| "95% of the maximum" without the baseline | A seven-day average already earns 94%. Say both, and that the days are backtested. |
| Anything that sounds like blackout prediction or grid security | Its ADR-008 tested that and rejected it. The app flags statistically unusual hours, nothing more. |
| "Solar makes power cheap", or any cause of a price | Prices and generation are shown side by side. The project calls that an observation, not a cause. |

Partial coverage is a feature of the write-up, not an embarrassment to manage.

The same goes for the RESRG figures on the site and the CV. Carlos withdrew
two on 27 Sep 2026 as not defensible in an interview: **~98% refresh runtime
and ~90% compute cost**. "800M+ rows" is out until he confirms what it counts.
Do not bring any of them back from an old commit or the old CV. The stock-load
figure is **~90% faster at ~30% lower cost**, his own work (Snowflake query
tuning, idle time removed), which replaces the older ~95%; that is the one he
stands behind.

What he does at RESRG, as he scoped it on 27 Sep 2026, so the CV, the site and
his LinkedIn claim the same: dbt at work is only the tests on what the KPI app
writes back (the heavy dbt is in the personal projects); email is for pipeline
notifications, never a data source; near-real-time inventory was shared with
the data engineering team, so it is not his claim; he deploys the Streamlit apps on AWS
himself, and Power BI does not run there. REST APIs are light at work: fine on
the CV, kept off LinkedIn.

Added by Carlos on 15 Nov 2026: at work he reaches OpenAI and other models
through Azure AI Foundry (so the stack says that, not "OpenAI API"), and uses
Fabric and Azure DevOps with Agile iterations. Airflow is coursework, not
production: keep it in the stack, never in an experience bullet.

Added by Carlos on 25 Dec 2026: he uses DAX, Git and T-SQL at RESRG, so they
count as used at work (DAX is on the CV only, see below). Power Market Lens stays off the CV for now;
it is on the site only.

Added by Carlos on 29 Dec 2026:

- His apps and dashboards serve supply chain, finance, purchasing, quality,
  operations, HR and EHS.
- He designed and built an app that extracts data from documents with GPT models
  on Azure AI Foundry: **100,000+ documents in three months, 10+ types**, SQS,
  and Prefect queues for high, normal and bulk priority. That is everything that
  may be said. Never name document types, customers, suppliers, systems or
  amounts, and give no accuracy or hours-saved figure unless he supplies one.
- The site does not ask for a job. No "open to roles", no "if you're hiring", no
  certifications in preparation. `status` in `site.toml` turns a badge on if he
  wants one. Relocation is on the CV only.
- Retro-billing is a supporting detail, never a headline figure.

Added by Carlos on 30 Dec 2026:

- The home page leads with results for the business. AI has no section of its
  own: it appears where it produced a result, and in "How I work".
- He uses Make and Azure Pipelines at RESRG.
- scikit-learn, LightGBM and SHAP are not in the stack: machine learning is not
  his focus now. Basic or minor tools (DAX, Bash, linters) are on the CV only.
- Introduce him as an engineer with a master's in data analysis and process
  improvement. The biomedical degree is stated under Education, not in the bio.
- No copy that makes his work sound small, such as "a process that still runs
  on spreadsheets". Only his apps run on AWS; Power BI does not.

Also from Carlos, 15 Nov 2026: he automated customer retro-billing at RESRG,
**~99% less manual work** (labour/SG&A) with a **100% match** against the
manual figures. The amounts involved are confidential: never write euros,
"millions", customer names or any revenue or working-capital figure for it.

Usage, also from Carlos on 15 Nov 2026: **100+ users** of his apps and Power
BI dashboards, counted from Prometheus (apps) and Power BI usage, from
executives to plant managers and the people who report to them. Don't call
them all executives, and don't add "weekly" or "daily" unless he gives it.

## Before saying it is done

```bash
make brand-check site-check                                  # must exit 0
lychee --config lychee.toml './**/*.html' './*.md' './docs/**/*.md'
.venv/bin/python tools/render-check.py --shots /tmp/shots    # must exit 0
```

Then **open the screenshots**. `render-check.py` fails on overflow, broken
images and console errors, but a layout can be wrong without any of those: a
label rail once dropped paragraphs into a 190px column and passed every check
above. Only looking caught it.

Also parse every touched HTML file for tag balance — an unclosed `<div>` in a
case study does not fail any of the above, and silently collapses the layout.
That one has bitten twice.

After pushing, `gh run list` and a `curl | grep` against the live URL, because
"the commit landed" is not the same claim as "the page says what I meant".

## Conventions

Conventional Commits. Branch and open a PR rather than pushing to `main`; the
link check runs on PRs, which is the point of having it.

Copy is British English, plain, and short. Match the voice already on the page:
concrete nouns, no "leveraged", no "passionate", no em-dash-joined superlatives.
If an existing entry is three bullets, write three bullets.
