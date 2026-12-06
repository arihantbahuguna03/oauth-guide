"""Build a static version of the site from guides/, data/ops_table.csv and
data/scorecard.md. Use this for a shareable hosted copy (GitHub Pages, Vercel,
Netlify). The live search box only works via server.py; on the static site the
library and guides are browsable and the search box links to the repo instead.

    python build_site.py      ->  site/

Pages:
    index.html        guide library + difficulty scale
    pipeline.html     the library as Composio's supply pipeline (metrics + table)
    accuracy.html     agent accuracy vs real setups (scorecard)
    guides/<app>.html one shareable page per guide
"""

import csv
import html
import json
import re
import shutil
import statistics
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "agent"))
import render_html as rh  # noqa: E402

GUIDES, DATA, LOGS, SITE = ROOT / "guides", ROOT / "data", ROOT / "setup-logs", ROOT / "site"


def load_guides():
    out = []
    for js in sorted(GUIDES.glob("*.json")):
        g = json.loads(js.read_text())
        g["_slug"] = js.stem
        out.append(g)
    return out


def load_ops():
    path = DATA / "ops_table.csv"
    if not path.exists():
        return []
    with path.open() as f:
        return list(csv.DictReader(f))


def build_index(guides, ops):
    cards = "".join(
        rh.guide_card(g, ops.get(g["app"].lower(), {}).get("on_composio_managed",
                      g.get("_managed", "No"))) for g in guides
    ) or "<p style='color:var(--muted)'>No guides yet.</p>"
    hero = """
    <div class=hero><div class=wrap>
      <h1>Know what it takes to get an app's OAuth approved, before you start.</h1>
      <p>Look up any app. Get a guide you can follow and share: how hard it is,
         how long it takes, the exact steps, and where you'll get blocked.</p>
      <form class=search onsubmit="alert('Live generation runs in the local server. See the README: python server.py');return false">
        <input placeholder="Try Slack, Gmail or Shopify (only these are live right now)" autocomplete=off>
        <button type=submit>Generate guide</button>
      </form>
      <div class=hint>This hosted copy is read-only. Run <code>python server.py</code> for live generation.</div>
      """+rh.demo_button()+"""
    </div></div>"""
    lib = f"""
    <section><div class=wrap><p class=eyebrow>Guide library</p>
      <div class=grid>{cards}</div></div></section>
    <section><div class=wrap><p class=eyebrow>How difficulty is scored</p>
      {rh.scale_block()}</div></section>"""
    return rh.shell("oauth.guide — OAuth setup guides for AI builders", "index.html", hero + lib)


def build_pipeline(rows):
    n = len(rows)
    live = sum(1 for r in rows if r["status"] == "Live")
    gaps = n - live
    reads = [int(r["tier_read"]) for r in rows if r.get("tier_read", "").isdigit()]
    claims = sum(int(r["claims_total"] or 0) for r in rows)
    ok = sum(int(r["claims_supported"] or 0) for r in rows)
    m = [("Apps tracked", n), ("Live (Composio managed)", live), ("Supply gaps", gaps),
         ("Median read-access tier", statistics.median(reads) if reads else "—"),
         ("Claims passing auto-check", f"{round(100*ok/claims)}%" if claims else "—")]
    metric_css = ("<style>.mt{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));"
                  "gap:0;margin:20px 0;border:1px solid var(--line);border-right:0}"
                  ".mt .m{background:var(--panel);border-right:1px solid var(--line);padding:18px}"
                  ".mt .m b{display:block;font-size:28px;letter-spacing:-.02em;font-weight:700}"
                  ".mt .m span{color:var(--muted);font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.03em}"
                  ".pt{width:100%;border-collapse:collapse;font-size:13px;margin-top:8px}"
                  ".pt th,.pt td{border:1px solid var(--line);padding:9px 11px;text-align:left}"
                  ".pt th{background:var(--panel2);color:var(--muted);font-family:var(--mono);font-size:11px;"
                  "text-transform:uppercase;letter-spacing:.03em;font-weight:500}"
                  ".ph1{font-size:34px;letter-spacing:-.03em;margin:0 0 8px;font-weight:700}</style>")
    metrics = "".join(f"<div class=m><b>{v}</b><span>{k}</span></div>" for k, v in m)
    head = ["App", "Managed", "Sign-in", "Read", "Write", "Status", "Main blocker", "Est. wait", "Checked"]
    trs = "".join("<tr>" + "".join(f"<td>{html.escape(str(x))}</td>" for x in (
        r["app"], r["on_composio_managed"], r["tier_sign_in"], r["tier_read"], r["tier_write"],
        r["status"], r["main_blocker"], r["est_wait"], r["last_checked"])) + "</tr>" for r in rows)
    body = f"""{metric_css}<section><div class=wrap>
      <p class=eyebrow>Supply pipeline</p>
      <h1 class=ph1>How I'd run this at Composio</h1>
      <p style="color:var(--muted);max-width:640px">The same library, viewed as supply: what's live,
        what's blocked, and how healthy the evidence is. Measured on supply and the health of supply, not usage.</p>
      <div class=mt>{metrics}</div>
      <table class=pt><tr>{''.join(f'<th>{h}</th>' for h in head)}</tr>{trs}</table>
      <p class=hint style="margin-top:14px">Status flow: Researched &rarr; Guide ready &rarr; OAuth app created &rarr;
        In review &rarr; Approved &rarr; Live. To scale to 100 apps, the agent fills the first two columns; a human owns the rest.</p>
    </div></section>"""
    return rh.shell("Supply pipeline", "pipeline.html", body)


def build_accuracy():
    path = DATA / "scorecard.md"
    inner = (markdown.markdown(path.read_text(), extensions=["tables"]) if path.exists()
             else "<h1>Evidence & accuracy</h1><p style='color:var(--muted)'>Run "
                  "<code>python agent/scorecard.py report</code> after the hands-on setups to populate this.</p>")
    style = ("<style>.doc{max-width:820px;margin:0 auto}.doc h1{font-size:28px;letter-spacing:-.02em}"
             ".doc table{width:100%;border-collapse:collapse;font-size:13px;margin:14px 0}"
             ".doc th,.doc td{border:1px solid var(--line);padding:8px 10px;text-align:left}"
             ".doc th{background:var(--panel2);color:var(--muted)}.doc code{background:var(--panel2);"
             "padding:1px 5px;border-radius:4px}</style>")
    body = f"{style}<section><div class=wrap><div class=doc>{inner}</div></div></section>"
    return rh.shell("Evidence & accuracy", "accuracy.html", body)


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "guides").mkdir(parents=True)
    guides, rows = load_guides(), load_ops()
    ops = {r["app"].lower(): r for r in rows}
    from demo_anim import write_demo
    write_demo(SITE)
    (SITE / "index.html").write_text(build_index(guides, ops))
    (SITE / "pipeline.html").write_text(build_pipeline(rows))
    (SITE / "accuracy.html").write_text(build_accuracy())
    for g in guides:
        managed = ops.get(g["app"].lower(), {}).get("on_composio_managed", g.get("_managed", "No"))
        # per-guide page needs ../ nav links and ../demo*.html for the modal iframe
        pagehtml = rh.guide_page(g, managed).replace('href="index.html"', 'href="../index.html"') \
            .replace('href="pipeline.html"', 'href="../pipeline.html"') \
            .replace('href="accuracy.html"', 'href="../accuracy.html"') \
            .replace('data-src="demo.html"', 'data-src="../demo.html"') \
            .replace('data-src="demo-full.html"', 'data-src="../demo-full.html"')
        (SITE / "guides" / f"{g['_slug']}.html").write_text(pagehtml)
    print(f"Built site/ with {len(guides)} guides. Open site/index.html")


if __name__ == "__main__":
    main()
