"""Quality gate for LinkedIn drafts. Exit code 1 if any draft fails.

    python3 tools/check_post.py pending-approval/*.md
"""
import re, sys
from common import read_post

POST_LIMIT = 3000        # Zapier's LinkedIn action documents 3,000 characters
MAX_HASHTAGS = 3
BANNED = ["product manage", "product owner", "game-changer", "delve", "unlock your", "in today's fast-paced",
          "thrilled to announce", "comment yes", "tag a friend", "agree?", "leverage", "synergy", "world-class"]

def check(meta):
    body, errors = meta["body"], []
    article = meta.get("kind", "").startswith("LinkedIn article")
    if not article and len(body) > POST_LIMIT:
        errors.append(f"{len(body)} characters, limit {POST_LIMIT}")
    low = body.lower()
    errors += [f"banned phrase: {b}" for b in BANNED if b in low]
    if len(re.findall(r"(?<!\S)#\w+", body)) > MAX_HASHTAGS:
        errors.append("too many hashtags")
    if re.search(r"\d", body) and "https://" not in body:
        errors.append("has figures but no source link")
    if meta.get("link") and meta["link"] not in body:
        errors.append("the link in the header is not in the text")
    for k in ("date", "time", "title", "kind", "pillar", "review"):
        if not meta.get(k):
            errors.append(f"missing {k}")
    return errors

if __name__ == "__main__":
    bad = 0
    for f in sys.argv[1:]:
        m = read_post(f); e = check(m); bad += bool(e)
        print("FAIL" if e else "ok  ", f"{len(m['body']):5d}", f, "; ".join(e))
    sys.exit(bool(bad))
