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
    import json as _json
    lib_map = {g["app"].lower(): g["_slug"] for g in guides}
    LIBJSON = _json.dumps(lib_map)
    hero = """
    <style>
    .libnote{position:fixed;inset:0;background:rgba(10,10,10,.45);display:none;align-items:flex-start;justify-content:center;z-index:120;padding-top:16vh}
    .libnote.on{display:flex}
    .lncard{position:relative;background:#fff;border:1px solid var(--line2);max-width:460px;width:92%;padding:26px 26px 24px;box-shadow:0 24px 60px rgba(0,0,0,.22)}
    .lnx{position:absolute;top:10px;right:12px;background:none;border:0;font-size:24px;line-height:1;color:var(--muted);cursor:pointer;padding:4px 8px}
    .lnx:hover{color:var(--ink)}
    .lnh{font-size:19px;font-weight:700;letter-spacing:-.02em;margin:0 0 8px;padding-right:20px}
    .lnp{color:var(--muted);font-size:14px;line-height:1.55;margin:0 0 20px}
    .acwrap{position:relative;flex:1;display:flex}
    .acwrap>#appq{flex:1;width:100%}
    .aclist{position:absolute;top:100%;left:0;right:0;background:#fff;border:1px solid var(--line2);border-top:0;z-index:60;display:none;max-height:300px;overflow:auto}
    .aclist.on{display:block}
    .acitem{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 16px;cursor:pointer;font-size:14px;border-bottom:1px solid var(--line)}
    .acitem:last-child{border-bottom:0}
    .acitem:hover,.acitem.sel{background:var(--panel2)}
    .acitem .an{font-weight:600}
    .acitem .at{font-family:var(--mono);font-size:10px;text-transform:uppercase;letter-spacing:.03em;padding:2px 7px;border:1px solid var(--line);color:var(--muted);white-space:nowrap}
    .acitem .at.lib{color:#0a7d4b;border-color:#bfe8d4;background:#eefaf3}
    .acitem .at.gap{color:#9a6a00;border-color:#f0dfb0;background:#fdf6e3}
    .lnbtns{display:flex;gap:10px}
    .lnopen{flex:1;background:var(--ink);color:#fff;border:1px solid var(--ink);font:inherit;font-weight:600;padding:11px 14px;cursor:pointer}
    .lnref{flex:1;background:#fff;color:var(--ink);border:1px solid var(--line2);font:inherit;font-weight:600;padding:11px 14px;cursor:pointer}
    .lnref:hover{background:var(--panel2)}
    .lnopen:hover{opacity:.9}
    </style>
    <div class=hero><div class=wrap>
      <h1>Know what it takes to get an app's OAuth approved, before you start.</h1>
      <p>Look up any app. Get a guide you can follow and share: how hard it is,
         how long it takes, the exact steps, and where you'll get blocked.</p>
      <form class=search onsubmit="return liveGen(event)">
        <div class=acwrap>
          <input id=appq placeholder="Try Gmail, Notion, Linear, anything" autocomplete=off required
                 oninput="acFilter()" onkeydown="acKey(event)" onfocus="acFilter()">
          <div id=aclist class=aclist></div>
        </div>
        <button id=genbtn type=submit>Generate guide</button>
      </form>
      <div class=hint>Not in the library? The agent researches it live from official docs. If the demo has been idle it may take ~30s to wake.</div>
      <div id=live><div class=logbox id=log></div></div>
      """+rh.demo_button()+"""
    </div></div>
    <div id=libnote class=libnote><div class=lncard>
      <button class=lnx onclick="lnClose()" aria-label="Close">&times;</button>
      <div class=lnh id=lnh>This app is already in the library</div>
      <p class=lnp id=lnp>You can open the ready-made guide, or have the agent research it again from scratch.</p>
      <div class=lnbtns>
        <button class=lnopen id=lnopen>Open library guide</button>
        <button class=lnref id=lnref>Research again</button>
      </div>
    </div></div>
    <script>
    var BACKEND="https://oauth-guide-zwrm.onrender.com";
    var LIB=__LIBJSON__;
    // Curated suggestions. type: 'lib' already in library (instant), 'managed'
    // Composio runs it (connect today), 'gap' no managed app (bring your own).
    var SUGG=[
      {n:"GitHub",t:"lib"},{n:"Gmail",t:"lib"},{n:"Slack",t:"lib"},{n:"Shopify",t:"lib"},
      {n:"Notion",t:"managed"},{n:"Linear",t:"managed"},{n:"Discord",t:"managed"},
      {n:"Google Drive",t:"managed"},{n:"Google Calendar",t:"managed"},{n:"Dropbox",t:"managed"},
      {n:"Figma",t:"managed"},{n:"Jira",t:"managed"},{n:"HubSpot",t:"managed"},{n:"Stripe",t:"managed"},
      {n:"Zoom",t:"lib"},{n:"Trello",t:"managed"},{n:"Asana",t:"managed"},{n:"Salesforce",t:"managed"},
      {n:"LinkedIn",t:"managed"},{n:"Airtable",t:"managed"},{n:"Intercom",t:"managed"},{n:"Zendesk",t:"managed"},
      {n:"Google Forms",t:"gap"},{n:"Google Chat",t:"gap"},{n:"Webflow",t:"gap"},{n:"Calendly",t:"managed"}
    ];
    var TLABEL={lib:"In library",managed:"Managed",gap:"Supply gap"};
    var acSel=-1, acMatches=[];
    function acRender(){
      var box=document.getElementById('aclist');
      if(!acMatches.length){box.classList.remove('on');box.innerHTML='';return;}
      box.innerHTML=acMatches.map(function(m,i){
        var cls=m.t==='lib'?'lib':(m.t==='gap'?'gap':'');
        return '<div class="acitem'+(i===acSel?' sel':'')+'" data-i="'+i+'">'+
               '<span class=an>'+m.n+'</span><span class="at '+cls+'">'+TLABEL[m.t]+'</span></div>';
      }).join('');
      box.classList.add('on');
      box.querySelectorAll('.acitem').forEach(function(el){
        el.onmousedown=function(e){e.preventDefault();acPick(acMatches[+el.getAttribute('data-i')].n);};
      });
    }
    function acFilter(){
      var q=document.getElementById('appq').value.trim().toLowerCase();
      acSel=-1;
      if(!q){acMatches=SUGG.slice(0,6);acRender();return;}  // show a few on focus
      acMatches=SUGG.filter(function(m){return m.n.toLowerCase().indexOf(q)>-1;}).slice(0,8);
      acRender();
    }
    function acPick(name){
      // Fill the box only. Research starts only when the user presses Generate.
      var inp=document.getElementById('appq');
      inp.value=name;
      document.getElementById('aclist').classList.remove('on');
      inp.focus();
    }
    function acKey(e){
      var box=document.getElementById('aclist');
      if(!box.classList.contains('on'))return;
      if(e.key==='ArrowDown'){e.preventDefault();acSel=Math.min(acSel+1,acMatches.length-1);acRender();}
      else if(e.key==='ArrowUp'){e.preventDefault();acSel=Math.max(acSel-1,0);acRender();}
      else if(e.key==='Enter'&&acSel>=0){e.preventDefault();acPick(acMatches[acSel].n);}
      else if(e.key==='Escape'){box.classList.remove('on');}
    }
    document.addEventListener('click',function(e){
      if(!e.target.closest('.acwrap'))document.getElementById('aclist').classList.remove('on');
    });
    var _pendingSlug=null, _pendingApp=null;
    function lnClose(){ document.getElementById('libnote').classList.remove('on'); }
    function lnShow(app, slug){
      _pendingApp=app; _pendingSlug=slug;
      document.getElementById('lnh').textContent=app+' is already in the library';
      document.getElementById('libnote').classList.add('on');
    }
    function runLive(app){
      var btn=document.getElementById('genbtn'); btn.disabled=true; btn.textContent='Working';
      var live=document.getElementById('live'); var log=document.getElementById('log');
      live.classList.add('on'); log.innerHTML='';
      function line(t,cls){var d=document.createElement('div'); if(cls)d.className=cls; d.textContent=t; log.appendChild(d); log.scrollTop=log.scrollHeight;}
      line('Waking the agent and starting research. This can take up to a minute on the free demo.');
      var es=new EventSource(BACKEND+'/generate?app='+encodeURIComponent(app));
      es.onmessage=function(ev){
        var d=JSON.parse(ev.data);
        if(d.log){ line(d.log, (d.log.indexOf('search')===0||d.log.indexOf('verify')===0)?'s':''); }
        if(d.done){ es.close(); window.location=BACKEND+'/guides/'+d.slug; }
        if(d.error){ es.close(); line('Could not finish: '+d.error);
          btn.disabled=false; btn.textContent='Generate guide'; }
      };
      es.onerror=function(){ es.close(); line('The live demo is waking up or unavailable. Try again in ~30s, or browse the ready guides below.');
        btn.disabled=false; btn.textContent='Generate guide'; };
    }
    function liveGen(e){
      e.preventDefault();
      var app=document.getElementById('appq').value.trim(); if(!app)return false;
      var slug=LIB[app.toLowerCase()];
      if(slug){ lnShow(app, slug); return false; }   // already in library: ask first
      runLive(app);
      return false;
    }
    document.getElementById('lnopen').onclick=function(){ if(_pendingSlug) window.location='guides/'+_pendingSlug+'.html'; };
    document.getElementById('lnref').onclick=function(){ lnClose(); if(_pendingApp) runLive(_pendingApp); };
    </script>"""
    hero = hero.replace("__LIBJSON__", LIBJSON)
    lib = f"""
    <section><div class=wrap><p class=eyebrow>Guide library</p>
      <div class=grid>{cards}</div></div></section>
    <section><div class=wrap><p class=eyebrow>How difficulty is scored</p>
      {rh.scale_block()}</div></section>"""
    return rh.shell("oauth.guide: OAuth setup guides for AI builders", "index.html", hero + lib)


def build_pipeline(rows):
    """Operating view of the supply function: the metrics the role is measured on
    (supply and the health of supply), computed from real records, plus the
    per-app pipeline and the operating model for scaling to 100 apps."""
    guides = load_guides()
    n = len(rows)
    live = sum(1 for r in rows if r["status"] == "Live")
    ready = sum(1 for r in rows if r["status"] == "Guide ready")
    gaps = sum(1 for r in rows if r["on_composio_managed"] == "No")
    managed = sum(1 for r in rows if r["on_composio_managed"] == "Yes")
    reads = [int(r["tier_read"]) for r in rows if r.get("tier_read", "").isdigit()]
    # claim-level verification coverage
    claims = sum(len(g.get("claims", [])) for g in guides)
    supported = sum(1 for g in guides for c in g.get("claims", []) if c.get("check") == "supported")
    # first-pass QA: a guide passes clean if none of its claims were contradicted
    def has_contradiction(g):
        return any(c.get("check") == "contradicted" for c in g.get("claims", []))
    clean = sum(1 for g in guides if not has_contradiction(g))
    reworked = n - clean
    # toolkit health: live apps whose guide has an unresolved contradiction are "watch"
    watch = sum(1 for g in guides if has_contradiction(g))
    verified_by_hand = 0  # none yet; honest

    primary = [
        ("Guides researched", f"{n}", "documentation supply, this build"),
        ("Managed-auth apps", f"{managed}/{n}", "Composio-managed OAuth, connect today"),
        ("Supply gaps", f"{gaps}", "no managed app, bring your own"),
        ("Verification coverage", f"{round(100*supported/claims)}%" if claims else "n/a", f"{supported}/{claims} claims sourced + confirmed"),
    ]
    secondary = [
        ("First-pass QA rate", f"{round(100*clean/n)}%" if n else "n/a", f"{clean}/{n} guides clean, no contradiction"),
        ("Rework rate", f"{round(100*reworked/n)}%" if n else "n/a", f"{reworked}/{n} needed a claim corrected"),
        ("Median read tier", f"{statistics.median(reads)}" if reads else "n/a", "across tracked apps"),
        ("Hand-verified", f"{verified_by_hand}/{n}", "real setup attempts, pending"),
    ]
    def tiles(items):
        return "".join(f'<div class=m><b>{v}</b><span class=mk>{k}</span><span class=md>{d}</span></div>'
                       for k, v, d in items)

    metric_css = ("<style>"
                  ".mt{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:0;margin:18px 0;border:1px solid var(--line);border-right:0}"
                  ".mt .m{background:var(--panel);border-right:1px solid var(--line);border-bottom:1px solid var(--line);padding:18px}"
                  ".mt .m b{display:block;font-size:30px;letter-spacing:-.02em;font-weight:700;line-height:1}"
                  ".mt .m .mk{display:block;margin-top:10px;color:var(--ink);font-size:13px;font-weight:600}"
                  ".mt .m .md{display:block;margin-top:3px;color:var(--muted2);font-family:var(--mono);font-size:10.5px}"
                  ".pt{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:10px}"
                  ".pt th,.pt td{border:1px solid var(--line);padding:9px 11px;text-align:left}"
                  ".pt th{background:var(--panel2);color:var(--muted);font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.03em;font-weight:500}"
                  ".ph1{font-size:34px;letter-spacing:-.03em;margin:0 0 8px;font-weight:700}"
                  ".flow{display:flex;flex-wrap:wrap;gap:0;margin:8px 0 4px;border:1px solid var(--line);width:fit-content}"
                  ".flow .st{padding:9px 15px;font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.03em;border-right:1px solid var(--line);color:var(--muted)}"
                  ".flow .st:last-child{border-right:0}"
                  ".flow .st.auto{background:#f0f0ff;color:var(--accent)}"
                  ".flow .st.human{background:var(--panel2);color:var(--ink)}"
                  ".op{display:grid;grid-template-columns:1fr 1fr;gap:0;border:1px solid var(--line);border-right:0;margin-top:10px}"
                  ".op .c{border-right:1px solid var(--line);padding:16px 18px}"
                  ".op .c h3{font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted2);margin:0 0 10px;font-weight:500}"
                  ".op .c ul{margin:0;padding-left:16px}.op .c li{font-size:13px;line-height:1.5;margin-bottom:7px}"
                  "@media(max-width:640px){.op{grid-template-columns:1fr}}"
                  "</style>")

    head = ["App", "Managed", "Sign-in", "Read", "Write", "Status", "Main blocker", "Est. wait", "Checked"]
    trs = "".join("<tr>" + "".join(f"<td>{html.escape(str(x))}</td>" for x in (
        r["app"], r["on_composio_managed"], r["tier_sign_in"], r["tier_read"], r["tier_write"],
        r["status"], r["main_blocker"], r["est_wait"], r["last_checked"])) + "</tr>" for r in rows)

    body = f"""{metric_css}<section><div class=wrap>
      <p class=eyebrow>Supply pipeline</p>
      <h1 class=ph1>How I'd run this at Composio</h1>
      <p style="color:var(--muted);max-width:660px">The library, viewed as the supply function: what is live, what is
        blocked, and how healthy the evidence is. Measured on supply and the health of supply, not usage. Every number
        below comes from the real guide records, not a mockup. One distinction this view keeps strict: a guide being
        ready is documentation supply, not a live integration. Managed-auth apps can be connected today; a supply gap has
        a guide but still needs its own OAuth app built and approved before it is live.</p>

      <p class=eyebrow style="margin-top:34px">Supply</p>
      <div class=mt>{tiles(primary)}</div>

      <p class=eyebrow style="margin-top:14px">Quality &amp; health</p>
      <div class=mt>{tiles(secondary)}</div>

      <p class=eyebrow style="margin-top:34px">Per-app pipeline</p>
      <table class=pt><tr>{''.join(f'<th>{h}</th>' for h in head)}</tr>{trs}</table>

      <p class=eyebrow style="margin-top:34px">The operating model</p>
      <div class=flow>
        <span class="st auto">Researched</span><span class="st auto">Guide ready</span>
        <span class="st human">App created</span><span class="st human">In review</span>
        <span class="st human">Approved</span><span class="st human">Live</span>
      </div>
      <p class=hint style="margin:8px 0 0">Blue stages the agent does. Grey stages need a human login or a provider action.</p>
      <div class=op>
        <div class=c><h3>What the agent does, so I don't</h3>
          <ul><li>Research each provider's setup and review rules from official docs.</li>
          <li>Rate the tier per permission level and flag the main blocker.</li>
          <li>Draft the guide and fact-check every claim against its source.</li>
          <li>Flag which apps are supply gaps and which are cheap wins.</li></ul></div>
        <div class=c><h3>How this scales to 100</h3>
          <ul><li>The agent fills the first two pipeline stages for any app, on demand.</li>
          <li>A human owns app creation, review submission and QA sign-off.</li>
          <li>First-pass QA and rework rate tell me which providers need a better template.</li>
          <li>Verification coverage tells me which guides are safe to publish.</li></ul></div>
      </div>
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
            # verdict bucket for filtering: supported vs needs-attention
            bucket = "ok" if chk == "supported" else "attn"
            rows_html += (
                f'<tr data-app="{app}" data-v="{bucket}"><td class=app>{app}</td>'
                f'<td>{html.escape(c.get("text",""))}</td>'
                f'<td><span class="pill {lab}">{lab}</span></td>'
                f'<td><span class="vd {verdict_cls}">{html.escape(chk)}</span></td>'
                f'<td class=note>{note or "n/a"}</td>'
                f'<td>{src}</td></tr>'
            )
    pct = round(100 * supported / total) if total else 0
    today = _dt.date.today().isoformat()
    n_guides = len(guides)
    app_names = [html.escape(g["app"]) for g in guides]
    app_chips = ''.join(f'<button class=chip data-fapp="{a}">{a}</button>' for a in app_names)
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
             ".acc .how{color:var(--muted);max-width:640px;line-height:1.6;margin:4px 0 2px}"".fbar{display:flex;flex-wrap:wrap;gap:16px;align-items:center;margin:18px 0 2px}"".fgrp{display:flex;gap:6px;align-items:center;flex-wrap:wrap}"".fgrp .fl{font-family:var(--mono);font-size:10.5px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted2);margin-right:2px}"".chip{font-family:var(--mono);font-size:11px;padding:4px 10px;border:1px solid var(--line);background:var(--bg);color:var(--muted);cursor:pointer;border-radius:6px}"".chip:hover{border-color:var(--line2);color:var(--ink)}"".chip.on{background:var(--ink);border-color:var(--ink);color:#fff}"".fcount{font-size:12px;color:var(--muted2);margin:8px 0 0;font-variant-numeric:tabular-nums}"".acc tr.hide{display:none}</style>")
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
      <div class=fbar>
        <div class=fgrp><span class=fl>App</span>
          <button class="chip on" data-fapp="all">All</button>{app_chips}</div>
        <div class=fgrp><span class=fl>Verdict</span>
          <button class="chip on" data-fv="all">All</button>
          <button class=chip data-fv="ok">Supported</button>
          <button class=chip data-fv="attn">Needs attention</button></div>
      </div>
      <p class=fcount id=fcount></p>
      <table id=evtable><tr><th>App</th><th>Claim</th><th>Label</th><th>Fact-check</th><th>What the check found</th><th>Source</th></tr>
      {rows_html}</table>
      <script>
      (function(){{
        var fApp="all",fV="all";
        var rows=[].slice.call(document.querySelectorAll('#evtable tr[data-app]'));
        var total=rows.length;
        function apply(){{
          var shown=0;
          rows.forEach(function(r){{
            var ok=(fApp==="all"||r.getAttribute("data-app")===fApp)
                 &&(fV==="all"||r.getAttribute("data-v")===fV);
            r.classList.toggle("hide",!ok); if(ok)shown++;
          }});
          var fc=document.getElementById('fcount');
          fc.textContent = (fApp==="all"&&fV==="all") ? ("Showing all "+total+" claims")
                            : ("Showing "+shown+" of "+total+" claims");
        }}
        function wire(attr,set){{
          document.querySelectorAll('[data-'+attr+']').forEach(function(b){{
            b.onclick=function(){{
              var grp=this.parentNode;
              grp.querySelectorAll('.chip').forEach(function(c){{c.classList.remove('on');}});
              this.classList.add('on'); set(this.getAttribute('data-'+attr)); apply();
            }};
          }});
        }}
        wire('fapp',function(v){{fApp=v;}});
        wire('fv',function(v){{fV=v;}});
        apply();
      }})();
      </script>
      <p class=how style="margin-top:18px">Not yet done: none of these {n_guides} guides has been verified by a real hands-on setup attempt yet.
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
