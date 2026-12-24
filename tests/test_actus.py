"""Guides /fr/actualites/ : titres, liens entrants, sitemap et liste blanche du compteur."""
import html
import re
from pathlib import Path

import actus

ROOT = Path(__file__).resolve().parent.parent


def _lire(p):
    return (ROOT / p.strip("/") / "index.html").read_text()


def test_titres_courts_et_uniques():
    t = [html.unescape(re.search(r"<title>(.*?)</title>", _lire(actus.BASE + s)).group(1)) for s in [""] + [a["slug"] for a in actus.ARTICLES]]
    assert len(set(t)) == len(t) and max(map(len, t)) <= 60, t


def test_liens_entrants_et_sitemap():
    sm, commune = (ROOT / "sitemap.xml").read_text(), _lire("/fr/commune/differdange/")
    assert _lire("/fr/").count(f'href="{actus.BASE}"') == 1
    for a in actus.ARTICLES:
        u = f"{actus.BASE}{a['slug']}/"
        assert commune.count(f'href="{u}"') == 1 and sm.count(f"<loc>{actus.SITE}{u}</loc>") == 1
        assert a["calcul"][1] in _lire(u)
    assert commune.index('id="actus-h"') < commune.index('id="tailles"')


def test_guides_dans_le_compteur():
    e = (ROOT / "functions" / "e.js").read_text()
    assert all(a["slug"] in e for a in actus.ARTICLES) and "simville" in e
