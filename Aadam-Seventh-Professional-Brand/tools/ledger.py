"""Duplicate prevention. A SQLite ledger of everything published.

A post is a duplicate if its text matches an earlier one closely, or if the same
article link went out in the last REUSE_DAYS days. A long LinkedIn article may
reuse the link of the post that led to it.

    python3 tools/ledger.py check  pending-approval/x.md
    python3 tools/ledger.py record pending-approval/x.md https://www.linkedin.com/feed/update/...
"""
import datetime as dt, re, sqlite3, sys
from common import ROOT, read_post

DB = ROOT / "published-content" / "ledger.db"
SIMILAR, REUSE_DAYS = 0.5, 90

def connect(path=DB):
    if path != ":memory:":
        DB.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(path)
    con.execute("create table if not exists posts(id integer primary key, day text, title text, link text, body text, url text unique)")
    return con

def shingles(text, n=4):
    w = re.findall(r"\w+", re.sub(r"https?://\S+", "", text.lower()))
    return {tuple(w[i:i + n]) for i in range(max(1, len(w) - n + 1))}

def similarity(a, b):
    a, b = shingles(a), shingles(b)
    return len(a & b) / max(1, min(len(a), len(b)))

def find_duplicate(con, meta, today=None):
    today = today or dt.date.today()
    for day, title, link, body in con.execute("select day,title,link,body from posts"):
        if similarity(meta["body"], body) >= SIMILAR:
            return f"text too close to '{title}' ({day})"
        if link and link == meta.get("link") and not meta.get("kind", "").startswith("LinkedIn article") and (today - dt.date.fromisoformat(day)).days < REUSE_DAYS:
            return f"same link used on {day}"
    return None

def record(con, meta, url, today=None):
    dup = find_duplicate(con, meta, today)
    if dup:
        raise ValueError(dup)
    with con:
        con.execute("insert into posts(day,title,link,body,url) values(?,?,?,?,?)",
                    ((today or dt.date.today()).isoformat(), meta["title"], meta.get("link", ""), meta["body"], url))

if __name__ == "__main__":
    cmd, path = sys.argv[1:3]
    con, meta = connect(), read_post(path)
    if cmd == "record":
        record(con, meta, sys.argv[3]); print("recorded")
    else:
        d = find_duplicate(con, meta); print(d or "no duplicate"); sys.exit(bool(d))
