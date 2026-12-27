# Carlos De Manuel — Data & Analytics Engineer

Personal portfolio. Static HTML/CSS/JS, no build step, served from GitHub Pages
at **<https://carlosdmv7.github.io/personal-portfolio/>**.

## Structure

```
index.html                                  home
Makefile                                    make cv · make check · make og
404.html                                    served by Pages for any missing path; links absolute
AGENTS.md                                   repo conventions + the claims that would be false
projects/job-market-intelligence/           case study (own URL, title, og:image)
projects/spanish-housing-radar/             case study
styles.css                                  design system — tokens generated from carlosdmv7/brand
site.js                                     nav, accordion, reveal-on-scroll
freshness.js                                the freshness strip's live upgrade
data/freshness.json                          static fallback + schema reference
cv/cv.toml                                   the CV's single source: content + variants
cv/carlos-de-manuel-cv.pdf                   generated; linked from the hero and Contact
docs/freshness-contract.md                   status.json schema + CI snippet
lychee.toml                                  link-checker config (what's excluded, and why)
.github/workflows/link-check.yml             fails the build on any 4xx link
.github/workflows/brand.yml                  fails on contrast violations or token drift
images/{jmi,pml,shr}/                        app screenshots: case studies and home page cards
tools/make-og-images.py                      regenerates the 1200x630 og cards
tools/make-icons.py                          regenerates favicon/apple-touch PNGs
tools/make-shots.py                          downscales the app screenshots (JMI, Housing Radar)
tools/render-check.py                        renders every page at 5 widths; fails on overflow
tools/wake-apps.py                           wakes every linked Streamlit app; run every 6h by wake-apps.yml
tools/make-cv.py                             renders every CV variant to a one-page A4 PDF
```

## Ground rules

**Every figure on this site is read from an artefact, never typed from memory.**
dbt model and test counts come from each project's `target/manifest.json`; the
IND sponsor count is the row count of that project's seed CSV. If a number
changes, re-read the manifest — don't estimate.

Current values (Job Market Intelligence verified 19 Sep 2026; Power Market Lens 25 Dec 2026, Spanish Housing Radar 27 Dec 2026):

| | Job Market Intelligence | Spanish Housing Radar | Power Market Lens |
|---|---|---|---|
| dbt models | 9 (+1 seed) | 21 (+5 seeds) | 21 (+9 seeds) |
| dbt data tests | 53 | 212 | 216 (+10 unit tests) |
| sources | 5 job-board APIs | 4 (Idealista, INE price index, INE income, ministry appraisals) | ENTSO-E, Eurostat |
| app pages | 7 Streamlit pages | 5 web app pages (Next.js) | 3 Streamlit pages |
| other | 12,797 IND recognised sponsors | — | 12 bidding zones, from January 2024 |

Power Market Lens is on the home page only. Its case study waits for the price
forecast (that project's roadmap), and its card has no live line because it
publishes no `status.json` yet. It has no "Live app" link either: on 25 Dec
2026 the app answered every visitor with "The data is temporarily unavailable".
Link it once it loads; `wake-apps.yml` then keeps it awake. The prices its card quotes (22 Sep 2026, Spain)
were re-read from `power_prod.marts.fct_day_ahead_price_hourly` on 25 Dec 2026.

The Job Market Intelligence case study also quotes warehouse figures — open
roles per market, how much of the corpus the LLM has read — which move with
every daily run. Those carry the date they were measured, in the copy and in
the screenshot captions, rather than being presented as standing facts. Keep
the copy and the screenshots on the *same* run: the app prints its own counts
in every header, so a reader compares them without being asked to.

**Colour.** All 22 tokens live in `:root` in `styles.css`; there are no hex or
`rgba()` literals anywhere else in the file. `--petrol-900` is the only dark
surface (header band, footer band, freshness strip), always with `--sand-100`
text. `--amber-500` and `--sand-100` are never text on a light background.
`--rust-500` is graphical only; rust *text* and rust *fills with white labels*
use `--rust-700`.

Before shipping a colour change:

```bash
make brand-check      # exits non-zero on any violation or drift
```

The palette, the contrast pairs and the rules live in the shared
[brand](https://github.com/carlosdmv7/brand) package. `brand contrast` covers
every pair the stylesheet produces and lists the forbidden ones
(`--teal-500` on `--petrol-900`, amber/sand as text on light). A colour change
or a new pair is made there, then `make brand` brings it here.

**The freshness strip** shows real pipeline state per project and must never
show a spinner or an error. The full strip is on each case study; the home page
shows the same feed as one line per project card, so the first screen is left
to who Carlos is and what he gets done. A weekly pipeline sets
`data-fresh-hours="192"` on its row, so six days old reads as on schedule. Its fallback ships in the HTML already populated;
`freshness.js` only upgrades values on a successful fetch, reading each
project's `docs/status.json` from `raw.githubusercontent.com`. See
[docs/freshness-contract.md](docs/freshness-contract.md) — Job Market
Intelligence publishes its feed from the warehouse into its GitHub Pages
artifact, beside its dbt docs, so no commit ever lands on `main` for it.
Spanish Housing Radar commits its `docs/status.json` after each run. When a
fetch fails, the strip keeps the snapshot, which is the designed fallback
rather than a bug.

**Links.** A dead link is the most expensive failure this site can have: a
recruiter clicks "Live app", gets a 404, and there is no second click.
`.github/workflows/link-check.yml` runs [lychee](https://lychee.cli.rs) over
every HTML page and markdown file on push, on PRs, and weekly — the weekly run
is the one that matters, since a repo someone renames doesn't push a commit
here. Any 4xx fails the build.

```bash
lychee --config lychee.toml './**/*.html' './*.md' './docs/**/*.md'
```

A link can also be alive and useless. Streamlit Community Cloud puts an app to
sleep after a stretch without visits, and a sleeping app still answers 200, so
lychee passes it while the visitor gets a "this app has gone to sleep" page.
`.github/workflows/wake-apps.yml` opens every Streamlit app the site links to
in a real browser every six hours, wakes any that are asleep, and fails if one
does not come up. The app list is read from the HTML, so a new app is covered
as soon as a page links to it.

```bash
.venv/bin/python tools/wake-apps.py
```

Two things are excluded on purpose, both documented in `lychee.toml`: LinkedIn
(answers every bot with HTTP 999 whether or not the profile exists, so the
check can only ever be a false negative — verify that one by hand) and the
`status.json` feeds (a 404 there is the freshness strip's designed fallback).

## Regenerating assets

Both scripts need `pillow`, and the og cards need three fonts fetched once:

```bash
python3 -m venv .venv && .venv/bin/pip install pillow
mkdir -p fonts && cd fonts
curl -sSLO "https://github.com/google/fonts/raw/main/ofl/archivo/Archivo%5Bwdth,wght%5D.ttf"
curl -sSLO "https://github.com/google/fonts/raw/main/ofl/publicsans/PublicSans%5Bwght%5D.ttf"
curl -sSLO "https://github.com/google/fonts/raw/main/ofl/ibmplexmono/IBMPlexMono-Medium.ttf"
cd ..
.venv/bin/python tools/make-og-images.py --out images
.venv/bin/python tools/make-icons.py --out images
```

`fonts/` and `.venv/` are gitignored — the site loads its webfonts from Google
Fonts with `display=swap`.

The Job Market Intelligence screenshots are mirrored from that project's repo,
where they are captured against the live warehouse. They ship at 1440px in WebP
(~375 KB for the set, against 1.7 MB for the source PNGs) and every one is
lazy-loaded except the hero:

```bash
.venv/bin/python tools/make-shots.py --src ~/projects/job-market-intelligence/docs/img
```

Three of the repo's seven screens are used; `--only` overrides the selection.
Find Jobs is the one left out — My Fit already shows a ranked table of the same
postings. The selection is not cosmetic: when ADR 0011 folded the standalone
Netherlands visa page into Market Detail, `visa-sponsorship.png` stopped
existing and the case study had to move with it. If a screen disappears
upstream, this list is where it shows up.

Spanish Housing Radar's screens are captured from its live web app:

```bash
.venv/bin/python tools/capture-app.py --out /tmp/shots --only shr
.venv/bin/python tools/make-shots.py --src /tmp/shots
```

`images/pml/card.webp` is cut from that repo's `docs/img/spain.png`: the price
and generation charts for 10–12 Nov 2026, stacked, with the note between them
left out.

## The CV

The CV is generated, not edited. `cv/cv.toml` holds every fact once; each
variant in it picks a headline, a summary, and which bullets, projects and skill
groups to show, in what order. There is one variant today; old CVs belong on
your own machine, not here — everything in this repo is published. Edit the TOML, then:

```bash
.venv/bin/pip install jinja2 playwright pypdf
make cv          # or: .venv/bin/python tools/make-cv.py --preview
                 # fails on a 2nd page or on text an ATS would misread
make cv COMPANY=Booking   # also files the CV sent, a preview and cv.toml
                          # in ~/applications/<date>-booking/
```

The company goes on the command line, never into `cv.toml`: that file is
published, and so would be the list of places you applied to.

The same rules as the site apply to it: figures from artefacts, and the job
title rule in AGENTS.md.

### Cover letters

`make letter` renders a cover letter in the CV's design: same header, fonts and
colours, with name, contact line and headline read from `cv/cv.toml`. The first
run copies `cv/letter.example.toml` to `letters/letter.toml`; edit that copy for
each application and run `make letter` again. Each run files the letter, the CV
rendered from `cv/cv.toml` as it stands, a preview of each and a copy of both
TOMLs as sent in `~/applications/<date>-<company>/`, a record of what went where
and when. None of it is committed: `letters/` is gitignored
and the archive is outside the repo, because a letter names the company you are
applying to and this repo is public; the script refuses a letter that git would
commit. The preview PNG needs `pymupdf`.

## Local preview

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000/>. A plain `file://` open also works; the
freshness strip may or may not reach its feeds from a `file://` origin
depending on the browser, and falls back to the static snapshot when it can't —
which is the intended behaviour, just not the live one.
