# Shortcuts for the jobs this repo actually repeats. Each one is a single
# script in tools/; this file only saves typing their paths.
#
#   make site    rebuild index.html from content/site.toml and cv/cv.toml
#   make cv      regenerate the CV from cv/cv.toml (fails on 2 pages or ATS issues)
#                COMPANY=Booking also files it in ~/applications/<date>-booking/
#   make check   everything to run before opening a PR
#   make brand   rewrite the token block of styles.css from the shared brand
#   make og      regenerate the 1200x630 social cards
#   make letter  a cover letter in the CV's design, from letters/letter.toml
#                (gitignored), filed with the CV in ~/applications/<date>-<company>/
#
# One-time setup:  make setup

PY := .venv/bin/python

# The shared design system (github.com/carlosdmv7/brand), pinned by commit. The
# token block of styles.css is generated from it, and the tools import their
# palette from it. Bump the commit, run `make brand`, commit the diff.
BRAND_REF := git+https://github.com/carlosdmv7/brand@c3973c4a16bbbe57905ccc7d83a6cb94378b3bba
BRAND := uvx --from "$(BRAND_REF)" brand

.PHONY: setup site site-check cv check brand brand-check og letter

setup:
	python3 -m venv .venv
	.venv/bin/pip install pillow jinja2 playwright pypdf "brand @ $(BRAND_REF)"
	.venv/bin/playwright install chromium

site:
	$(PY) tools/make-site.py

# Fails when index.html was edited by hand or not rebuilt. CI runs it too.
site-check:
	$(PY) tools/make-site.py --check

cv:
	$(PY) tools/make-cv.py $(if $(COMPANY),--company "$(COMPANY)")

check: brand-check site-check
	$(PY) tools/render-check.py

# Every colour pair against WCAG AA, and styles.css against the brand. CI runs
# this target as is.
brand-check:
	$(BRAND) contrast
	$(BRAND) sync css styles.css --check

brand:
	$(BRAND) sync css styles.css

og:
	$(PY) tools/make-og-images.py --out images

L ?= letters/letter.toml

letter:
	$(PY) tools/make-letter.py $(L) --preview
