"""Shared helpers: read a post file, clean HTML."""
import html, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def read_post(path):
    _, head, body = Path(path).read_text(encoding="utf-8").split("---\n", 2)
    meta = {}
    for line in head.strip().splitlines():
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip().strip('"')
    meta["body"] = body.strip()
    return meta

def strip_html(s):
    s = re.sub(r"<(script|style|svg).*?</\1>", " ", s or "", flags=re.S)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()
