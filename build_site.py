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
    """Real evidence page built from every claim in every guide: what the agent
    concluded, whether a second pass could confirm it against the source, and
    what it corrected or could not verify."""
    import datetime as _dt
    guides = load_guides()
    LABELW = {"sourced": "Sourced", "uncertain": "Uncertain", "verified": "Verified"}
    total = supported = contradicted = unsupported = 0
    rows_html = ""
    for g in guides:
        app = html.escape(g["app"])
        for c in g.get("claims", []):
            total += 1
            chk = (c.get("check") or "not run").lower()
            if chk == "supported": supported += 1
            elif chk == "contradicted": contradicted += 1
            elif chk == "unsupported": unsupported += 1
            lab = LABELW.get(c.get("label"), "Uncertain")
            verdict_cls = {"supported": "ok", "contradicted": "bad",
                           "unsupported": "warn"}.get(chk, "warn")
            note = html.escape(c.get("check_note", "") or "")
            src = (f'<a href="{html.escape(c["source_url"])}" target=_blank>source</a>'
                   if c.get("source_url") else '<span class=ns>no source</span>')
            rows_html += (
                f'<tr><td class=app>{app}</td>'
                f'<td>{html.escape(c.get("text",""))}</td>'
                f'<td><span class="pill {lab}">{lab}</span></td>'
                f'<td><span class="vd {verdict_cls}">{html.escape(chk)}</span></td>'
                f'<td class=note>{note or "&mdash;"}</td>'
                f'<td>{src}</td></tr>'
            )
    pct = round(100 * supported / total) if total else 0
    today = _dt.date.today().isoformat()
    style = ("<style>.acc{max-width:980px;margin:0 auto}"
             ".acc .mt{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:0;margin:20px 0;border:1px solid var(--line);border-right:0}"
             ".acc .m{background:var(--panel);border-right:1px solid var(--line);padding:16px}"
             ".acc .m b{display:block;font-size:26px;font-weight:700;letter-spacing:-.02em}"
             ".acc .m span{color:var(--muted);font-family:var(--mono);font-size:10.5px;text-transform:uppercase;letter-spacing:.03em}"
             ".acc table{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:10px}"
             ".acc th,.acc td{border:1px solid var(--line);padding:9px 11px;text-align:left;vertical-align:top}"
             ".acc th{background:var(--panel2);color:var(--muted);font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.03em;font-weight:500}"
             ".acc td.app{font-weight:600;white-space:nowrap}.acc td.note{color:var(--muted);max-width:280px}"
             ".acc a{color:var(--accent)}.acc .ns{color:var(--muted2)}"
             ".vd{font-family:var(--mono);font-size:10px;text-transform:uppercase;padding:2px 7px;border:1px solid;letter-spacing:.02em}"
             ".vd.ok{color:#0a7d4b;border-color:#bfe8d4;background:#eefaf3}"
             ".vd.bad{color:#b42318;border-color:#f3c0bb;background:#fdeeec}"
             ".vd.warn{color:#9a6a00;border-color:#f0dfb0;background:#fdf6e3}"
             ".acc .how{color:var(--muted);max-width:640px;line-height:1.6;margin:4px 0 2px}</style>")
    metrics = (f'<div class=m><b>{total}</b><span>Claims checked</span></div>'
               f'<div class=m><b>{supported}</b><span>Supported</span></div>'
               f'<div class=m><b>{contradicted}</b><span>Contradicted</span></div>'
               f'<div class=m><b>{unsupported}</b><span>Unsupported</span></div>'
               f'<div class=m><b>{pct}%</b><span>Pass rate</span></div>')
    body = f"""{style}<section><div class=wrap><div class=acc>
      <p class=eyebrow>Evidence &amp; accuracy</p>
      <h1 style="font-size:32px;letter-spacing:-.03em;margin:0 0 10px;font-weight:700">How much of this can be trusted</h1>
      <p class=how>Each guide makes atomic claims. A second agent pass re-checks every claim against its cited source and
      marks it supported, contradicted, or unsupported. Anything not supported is labelled Uncertain and is never allowed
      to appear as a confident instruction or a guaranteed timeline. Checked on {today}.</p>
      <div class=mt>{metrics}</div>
      <table><tr><th>App</th><th>Claim</th><th>Label</th><th>Fact-check</th><th>What the check found</th><th>Source</th></tr>
      {rows_html}</table>
      <p class=how style="margin-top:18px">Not yet done: none of these three has been verified by a real hands-on setup attempt.
      The next step in the pipeline is to run each setup by hand and upgrade confirmed claims from Sourced to Verified.</p>
    </div></div></section>"""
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
