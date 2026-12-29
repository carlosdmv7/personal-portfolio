#!/usr/bin/env python3
"""Capture tall screenshots of the live apps for tools/make-shots.py.

Every page is captured at 2x and well past the point the case study cuts it;
make-shots.py then crops each one at an empty band of page background, never
through a chart or a table. Job Market Intelligence is loaded from `/~/+/`, the page Streamlit
Cloud frames, with `?embed=true`: no Cloud chrome, and the widgets are in the
top-level document, where the script can type into them.

Every page is captured 1440px wide, including the ones shown beside the prose
at ~590px. A narrower viewport would make the app's type larger there, but its
tables stop fitting: at 1000px the Deals table loses the column its caption is
about. The side figures link to the full image instead.

    .venv/bin/python tools/capture-app.py --out /tmp/shots

Spanish Housing Radar is a plain web page. Its home and its buy-or-rent panel are
captured on the best-priced flat of a town, whichever that is on the day.

A Cloud app that has gone to sleep serves a "Zzzz" page instead: open it in a
browser, wake it, and run this again once it has loaded.

Requires: playwright (and `playwright install chromium`).
"""
from __future__ import annotations

import argparse
import pathlib
import time

from playwright.sync_api import sync_playwright

JMI = "https://job-market-intelligence-carlosdmv7.streamlit.app/~/+"
SHR = "https://carlosdmv7.github.io/spanish-housing-radar/app"
PML = "https://carlosdmv7.github.io/power-market-lens/"
PAGES = {
    "jmi-home": f"{JMI}/",
    "jmi-my-fit": f"{JMI}/CV_Match",
    "jmi-market-detail": f"{JMI}/Market_Detail?market=NL",
}
# My Fit shows nothing until it has a CV: a short one that names a typical
# analytics-engineering stack, pasted the way a visitor would.
SAMPLE_CV = (
    "Data & Analytics Engineer. Python, SQL, dbt, Airflow, Prefect, Docker, Git, CI/CD. "
    "Snowflake, DuckDB, AWS. Pandas, machine learning, Power BI, Streamlit."
)
SETTLE_S = 15  # cold MotherDuck connection, then charts and maps painting


def capture_shr(browser, out: pathlib.Path) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=2, locale="en-GB")
    page.goto(f"{SHR}/en/", wait_until="networkidle", timeout=60_000)
    page.locator(".list > .card").first.wait_for()
    time.sleep(3)  # the basemap's tiles fade in
    page.screenshot(path=out / "shr-home.png")
    page.goto(f"{SHR}/en/?in=paterna&type=apartment", wait_until="networkidle")
    page.locator(".list > .card h3 a").first.click()
    page.locator(".rent-or-buy").wait_for()
    page.add_style_tag(content=".top { position: static !important }")
    page.locator(".rent-or-buy").screenshot(path=out / "shr-buy-or-rent.png")
    page.close()
    print("captured shr-home.png, shr-buy-or-rent.png", flush=True)


def capture_pml(browser, out: pathlib.Path) -> None:
    """The plan's chart for the latest day, narrow enough to read on a card."""
    page = browser.new_page(viewport={"width": 820, "height": 1000}, device_scale_factor=2, locale="en-GB")
    page.goto(PML, wait_until="networkidle", timeout=60_000)
    page.locator("main .card").first.screenshot(path=out / "pml-plan.png")
    page.close()
    print("captured pml-plan.png", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=pathlib.Path)
    ap.add_argument("--only", choices=["jmi", "shr", "pml"])
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        if args.only in (None, "shr"):
            capture_shr(browser, args.out)
        if args.only in (None, "pml"):
            capture_pml(browser, args.out)
        for name, url in PAGES.items() if args.only in (None, "jmi") else ():
            page = browser.new_page(viewport={"width": 1440, "height": 2400}, device_scale_factor=2)
            sep = "&" if "?" in url else "?"
            page.goto(f"{url}{sep}embed=true", wait_until="networkidle", timeout=120_000)
            time.sleep(SETTLE_S)
            if name == "jmi-my-fit":
                box = page.get_by_placeholder("Paste your CV here")
                box.fill(SAMPLE_CV)
                box.press("Control+Enter")
                time.sleep(SETTLE_S)
            page.screenshot(path=args.out / f"{name}.png")
            print(f"captured {name}.png", flush=True)
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
