#!/usr/bin/env python3
"""Add a month-end JSE master close CSV to zarswap.co.za.

Usage (from the repo root):
    python tools/add_close.py path/to/master_close_YYYY-MM-DD.csv [more.csv ...]
    python tools/add_close.py --rebuild      # re-embed everything in data/closes/

What it does:
  1. Validates each CSV (header, a single close date, numeric mtm / chg_bp).
  2. Copies it to data/closes/master_close_<date>.csv (overwrites same date).
  3. Embeds every close in data/closes/ into index.html between the
     /*DATA:BEGIN*/ and /*DATA:END*/ markers, so the site stays one file.
Then commit and push to main; GitHub Pages redeploys the site.
"""
import csv
import io
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLOSES = ROOT / "data" / "closes"
INDEX = ROOT / "index.html"
HEADER = ["date", "section", "group", "code", "maturity", "years",
          "measure", "mtm", "chg_bp", "cmp_date", "source"]
REQUIRED = {  # (section, group, code) rows the analytics rely on
    ("RATE", "Policy", "SARB POLICY"), ("RATE", "Fixing", "ZARONIA"),
    ("RATE", "Fixing", "JIBAR 3M"), ("INPUT", "SWAP", "10Y"),
    ("INPUT", "OIS SWAP", "OIS_10Y"), ("BOND", "Govt nominal", "R2035"),
}


def validate(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8-sig").strip().replace("\r\n", "\n")
    rows = list(csv.reader(io.StringIO(text)))
    head = [h.strip() for h in rows[0]]
    if head != HEADER:
        sys.exit(f"{path.name}: header mismatch\n  got      {head}\n  expected {HEADER}")
    body = [dict(zip(head, r)) for r in rows[1:] if any(c.strip() for c in r)]
    dates = {r["date"] for r in body}
    if len(dates) != 1:
        sys.exit(f"{path.name}: expected one close date, found {sorted(dates)}")
    date = dates.pop()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        sys.exit(f"{path.name}: bad date {date!r}")
    for i, r in enumerate(body, 2):
        for k in ("mtm", "chg_bp"):
            try:
                float(r[k] or 0)
            except ValueError:
                sys.exit(f"{path.name} line {i}: {k}={r[k]!r} is not numeric")
    have = {(r["section"], r["group"], r["code"]) for r in body}
    missing = REQUIRED - have
    if missing:
        sys.exit(f"{path.name}: missing required rows {sorted(missing)}")
    return date, text + "\n"


def embed() -> int:
    data = {}
    for p in sorted(CLOSES.glob("master_close_*.csv")):
        date, text = validate(p)
        data[date] = text
    html = INDEX.read_text(encoding="utf-8")
    blob = json.dumps(data, separators=(",", ":"))
    new, n = re.subn(r"/\*DATA:BEGIN\*/.*?/\*DATA:END\*/",
                     lambda _: f"/*DATA:BEGIN*/{blob}/*DATA:END*/", html, flags=re.S)
    if n != 1:
        sys.exit("index.html: DATA markers not found exactly once")
    INDEX.write_text(new, encoding="utf-8")
    return len(data)


def main(argv):
    CLOSES.mkdir(parents=True, exist_ok=True)
    args = [a for a in argv if a != "--rebuild"]
    for a in args:
        src = Path(a)
        date, _ = validate(src)
        dst = CLOSES / f"master_close_{date}.csv"
        if src.resolve() != dst.resolve():
            shutil.copyfile(src, dst)
        print(f"stored {dst.relative_to(ROOT)}")
    if not args and "--rebuild" not in argv:
        sys.exit(__doc__)
    n = embed()
    print(f"embedded {n} close(s) into index.html")


if __name__ == "__main__":
    main(sys.argv[1:])
