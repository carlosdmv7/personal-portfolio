"""Build index.html from content/site.toml, cv/cv.toml and content/home.html.j2.

    make site          # write index.html
    make site-check    # exit 1 if index.html is not what the sources produce (CI)

The words live in site.toml and the facts shared with the CV in cv.toml, so a
change is made once and the page keeps its markup. index.html is committed
because GitHub Pages serves the repo as it is: there is still no build on deploy.
"""

from __future__ import annotations

import html
import re
import sys
import tomllib
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
OUT = ROOT / "index.html"


def read(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def md(text: str, tag: str = "strong", cls: str = "") -> Markup:
    """**bold** becomes a tag; everything else is escaped."""
    attr = f' class="{cls}"' if cls else ""
    return Markup(re.sub(r"\*\*(.+?)\*\*", rf"<{tag}{attr}>\1</{tag}>", html.escape(text, quote=False)))


def heading(text: str) -> Markup:
    """Archivo's ampersand reads as an E at heading sizes; .amp borrows the body font's."""
    return Markup(html.escape(text, quote=False).replace("&amp;", '<span class="amp">&amp;</span>'))


def problems(cv: dict, site: dict, icons: dict) -> list[str]:
    """Mistakes that would still render, but as a broken image or an empty icon."""
    tools = [t for g in site["stack"]["groups"] for t in cv["skills"][g]["tools"] if t.get("site", True)]
    names = [t["icon"] for t in tools] + [cv["skills"][g]["icon"] for g in site["stack"]["groups"]]
    found = [f"no icon {n!r}" for n in names if not (n in icons or (ROOT / "images" / n).is_file())]
    found += [f"no image {p['image']!r}" for p in site["projects"]["items"] if not (ROOT / p["image"]).is_file()]
    return found


def build() -> str:
    cv, icons = read(ROOT / "cv/cv.toml"), read(CONTENT / "icons.toml")
    headline = next(iter(cv["variants"].values()))["headline"]
    site = tomllib.loads((CONTENT / "site.toml").read_text(encoding="utf-8").replace("{title}", headline))
    if found := problems(cv, site, icons):
        sys.exit("site.toml / cv.toml: " + "; ".join(found))

    def icon(name: str, cls: str = "icon") -> Markup:
        brand = ' fill="currentColor" stroke="none"' if name in ("linkedin", "github") else ""
        cls += " icon-brand" if brand else ""
        return Markup(f'<svg aria-hidden="true" focusable="false" class="{cls}" viewBox="0 0 24 24"{brand}>{icons[name]}</svg>')

    env = Environment(loader=FileSystemLoader(CONTENT), autoescape=True, undefined=StrictUndefined,
                      trim_blocks=True, lstrip_blocks=True, keep_trailing_newline=True)
    env.filters |= {"md": md, "heading": heading}
    env.globals["icon"] = icon
    return env.get_template("home.html.j2").render(cv=cv, person=cv["person"], headline=headline, **site)


def main() -> int:
    page = build()
    if "--check" in sys.argv[1:]:
        if OUT.read_text(encoding="utf-8") == page:
            print("index.html: up to date")
            return 0
        print("index.html does not match its sources. Edit content/site.toml or cv/cv.toml, "
              "never index.html, then run `make site`.", file=sys.stderr)
        return 1
    OUT.write_text(page, encoding="utf-8")
    print(f"index.html  {len(page) / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
