"""Build analytics-dashboard.html from the template, the paste pack and the visuals.

    python3 tools/build_dashboard.py      (needs ImageMagick and pdftoppm)
"""
import base64, json, re, subprocess
from common import ROOT

b64 = lambda p: base64.b64encode((ROOT / p).read_bytes()).decode()
clean = lambda s: re.sub(r"[`*]", "", s).strip()

def profile():
    out = []
    for block in re.split(r"^## ", (ROOT / "optimised-linkedin-profile.md").read_text(encoding="utf-8"), flags=re.M)[1:]:
        title, rest = block.split("\n", 1)
        parts = []
        for i, chunk in enumerate(re.split(r"```text\n(.*?)\n```", rest, flags=re.S)):
            if i % 2:
                parts.append({"code": chunk}); continue
            for para in re.split(r"\n(?=- )|(?<=\n)\n", "\n" + chunk):
                lines = para.strip().splitlines()
                if not lines: continue
                if all(l.startswith("- ") for l in lines):
                    items = [clean(l[2:]) for l in lines]
                    if parts and "li" in parts[-1]: parts[-1]["li"] += items
                    else: parts.append({"li": items})
                else:
                    parts.append({"text": clean(" ".join(lines))})
        out.append({"title": clean(title), "parts": parts})
    return out

def thumb(path):
    src = (ROOT / path).read_bytes()
    if path.endswith("pdf"):
        src = subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-r", "60", "-png", str(ROOT / path)], capture_output=True, check=True).stdout
    png = subprocess.run(["convert", "-", "-resize", "640x640", "-quality", "80", "webp:-"], input=src, capture_output=True, check=True).stdout
    return "data:image/webp;base64," + base64.b64encode(png).decode()

FILES = [
    ("banner-designs/banner-c-integrated.png", "Banner C, integrated (recommended)", "Your name, four subjects and the CEO role. The lower left stays clear for your photo."),
    ("banner-designs/banner-a-economist.png", "Banner A, economist", "Youth unemployment, Kerala and India, 2017-18 to 2023-24."),
    ("banner-designs/banner-b-ceo.png", "Banner B, CEO", "Puts the Academy first."),
    ("carousels/carousel-a-honest-seller.pdf", "Carousel A, the honest seller", "7 slides, for 5 January."),
    ("carousels/carousel-b-610-days.pdf", "Carousel B, 610 days", "7 slides, for 10 January."),
    ("carousels/carousel-c-41-percent.pdf", "Carousel C, the 41% pay rise", "6 slides, for 13 January."),
    ("infographics/infographic-1-lottery.png", "Infographic 1, ₹100 of lottery tickets", "For 8 January."),
    ("infographics/infographic-2-youth-jobs.png", "Infographic 2, young people and jobs", "For 31 January."),
]

if __name__ == "__main__":
    files = [{"title": t, "note": n, "alt": t, "name": p.split("/")[-1], "thumb": thumb(p)} for p, t, n in FILES]
    html = (ROOT / "tools/dashboard_template.html").read_text(encoding="utf-8")
    html = html.replace("@@SERIF@@", b64("banner-designs/source/serif.woff2")).replace("@@INTER@@", b64("banner-designs/source/inter.woff2"))
    html = html.replace("@@STATIC@@", json.dumps({"profile": profile(), "files": files}, ensure_ascii=False).replace("<", "\\u003c"))
    # The page loads the full files from files/<name>, published beside it.
    (ROOT / "analytics-dashboard.html").write_text(html, encoding="utf-8")
    print(len(html) // 1024, "KB")
