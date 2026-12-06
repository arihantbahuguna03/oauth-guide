"""Accuracy scorecard: agent claims vs what you saw in the real setup.

Step 1, after the agent runs:
    python agent/scorecard.py init slack
  -> creates setup-logs/slack-claims.csv with one row per agent claim.

Step 2, during/after your hands-on setup, fill the `hands_on` column with:
    confirmed | wrong | unchecked     (and a short note for "wrong")

Step 3:
    python agent/scorecard.py report
  -> prints the scorecard for every app and writes data/scorecard.md
"""

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDES, LOGS, DATA = ROOT / "guides", ROOT / "setup-logs", ROOT / "data"


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def init(app: str) -> None:
    slug = slugify(app)
    guide = json.loads((GUIDES / f"{slug}.json").read_text())
    LOGS.mkdir(exist_ok=True)
    out = LOGS / f"{slug}-claims.csv"
    if out.exists():
        sys.exit(f"{out} already exists; not overwriting your notes.")
    with out.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "claim", "agent_label", "auto_check", "hands_on", "note"])
        for c in guide.get("claims", []):
            w.writerow([c["id"], c["text"], c.get("label", ""), c.get("check", ""), "", ""])
    print(f"Created {out}. Fill the hands_on column: confirmed | wrong | unchecked")


def report() -> None:
    rows = []
    for path in sorted(LOGS.glob("*-claims.csv")):
        with path.open() as f:
            claims = list(csv.DictReader(f))
        n = len(claims)
        res = {k: sum(1 for c in claims if c["hands_on"].strip().lower() == k)
               for k in ("confirmed", "wrong", "unchecked")}
        blank = n - sum(res.values())
        auto_flag_right = sum(
            1 for c in claims
            if c["hands_on"].strip().lower() == "wrong" and c["auto_check"] != "supported")
        rows.append((path.name.replace("-claims.csv", ""), n, res["confirmed"],
                     res["wrong"], res["unchecked"] + blank, auto_flag_right))

    lines = ["| App | Agent claims | Confirmed by hand | Wrong | Couldn't check | "
             "Wrong claims the checker had already flagged |",
             "|---|---|---|---|---|---|"]
    tot = [0, 0, 0, 0, 0]
    for app, n, ok, bad, unk, flagged in rows:
        lines.append(f"| {app} | {n} | {ok} | {bad} | {unk} | {flagged}/{bad} |")
        for i, v in enumerate((n, ok, bad, unk, flagged)):
            tot[i] += v
    lines.append(f"| **Total** | {tot[0]} | {tot[1]} | {tot[2]} | {tot[3]} | {tot[4]}/{tot[2]} |")

    wrong = []
    for path in sorted(LOGS.glob("*-claims.csv")):
        with path.open() as f:
            for c in csv.DictReader(f):
                if c["hands_on"].strip().lower() == "wrong":
                    wrong.append(f"- **{path.name.replace('-claims.csv', '')} {c['id']}**: "
                                 f"{c['claim']} → {c['note'] or 'no note'}")
    md = "# Accuracy scorecard\n\n" + "\n".join(lines)
    if wrong:
        md += "\n\n## What the agent got wrong\n" + "\n".join(wrong)
    DATA.mkdir(exist_ok=True)
    (DATA / "scorecard.md").write_text(md + "\n")
    print(md)


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "init":
        init(sys.argv[2])
    elif len(sys.argv) == 2 and sys.argv[1] == "report":
        report()
    else:
        print(__doc__)
