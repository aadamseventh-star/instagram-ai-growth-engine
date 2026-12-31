"""Read every public post through the WordPress.com REST API and write the inventory.
Read-only: private drafts are never returned to an anonymous request.

    python3 tools/wordpress_inventory.py            rebuild wordpress-article-inventory.csv
    python3 tools/wordpress_inventory.py --new      list posts that are not in the CSV yet
"""
import csv, json, re, sys, time, urllib.error, urllib.request
from common import ROOT, strip_html

API = "https://public-api.wordpress.com/rest/v1.1/sites/aadamseventh.wordpress.com/posts/?number=100&page={}"
OUT = ROOT / "wordpress-article-inventory.csv"
THEORIES = ["marginal utility", "market for lemons", "cobra effect", "anticommons", "financial repression", "windfall",
            "shifting baseline", "baumol", "dutch disease", "liquidity trap", "money illusion", "kuznets", "multiplier",
            "game theory", "shrinkflation", "regressive tax", "sunk cost", "prisoner", "doughnut", "learned helplessness",
            "decoy", "crony capitalism", "stagflation"]
FIELDS = ["id", "title", "published", "url", "subjects", "opening_or_abstract", "evidence_signals", "theory", "audience",
          "linkedin_potential", "seo_keywords", "recommended_format", "words"]

def fetch(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError):
            if i == tries - 1:
                raise
            time.sleep(2 ** i)

def all_posts():
    page, out = 1, []
    while True:
        d = fetch(API.format(page)); out += d["posts"]
        if not d["posts"] or len(out) >= d["found"]:
            return out
        page += 1

def row(p):
    text, title = strip_html(p["content"]), strip_html(p["title"])
    n, year, low = len(text.split()), int(p["date"][:4]), text.lower()
    m = re.search(r"Abstract\.?\s+(.{80,420}?[.?!])\s", text)
    ev = [s for s in ("PLFS", "CAG", "PRS", "Economic Review", "RBI", "Census", "NFHS", "MoSPI", "RTI") if re.search(rf"\b{s}\b", text)]
    if n >= 2000 and year >= 2026: pot, fmt = "High", "Post + carousel" if n < 4500 else "Post + long article"
    elif n >= 900 and year >= 2025: pot, fmt = "Medium", "Post, after updating the figures"
    elif year >= 2023 and n >= 350: pot, fmt = "Low", "Use as a theory prompt only; figures are dated"
    else: pot, fmt = "None", "Do not feature (early notes, exam lists or personal posts)"
    cats = list(p["categories"])
    return dict(id=p["ID"], title=title or "(untitled)", published=p["date"][:10], url=p["URL"], subjects="; ".join(cats),
                opening_or_abstract=(m[1] if m else strip_html(p.get("excerpt"))[:300]), evidence_signals="; ".join(ev),
                theory="; ".join(t for t in THEORIES if t in title.lower() or low.count(t) >= 4),
                audience="Policy readers, researchers, informed public" if pot in ("High", "Medium") else "General" if pot == "Low" else "",
                linkedin_potential=pot, seo_keywords="; ".join(list(p["tags"])[:6]), recommended_format=fmt, words=n)

if __name__ == "__main__":
    posts = all_posts()
    if "--new" in sys.argv:
        with open(OUT, encoding="utf-8-sig") as f:
            known = {r["id"] for r in csv.DictReader(f)}
        for p in posts:
            if str(p["ID"]) not in known:
                print(p["date"][:10], strip_html(p["title"]), p["URL"])
    else:
        with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(map(row, posts))
        print(len(posts), "posts written")
