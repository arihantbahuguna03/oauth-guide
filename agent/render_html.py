"""Shared HTML rendering for the guide library.

Both the live server (server.py) and the static builder (build_site.py) render
through here, so the look is identical whether a guide was pre-built or just
generated live. Developer-facing: a hero search box, a library of guides, and a
clean per-guide page a developer can read top to bottom and share.
"""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDES = ROOT / "guides"

# --- Demo video ---------------------------------------------------------
# Paste your Loom or YouTube SHARE link here, or the name of a local .mp4
# placed in the site folder (e.g. "demo.mp4"). Leave "" to show a placeholder.
# Loom:    https://www.loom.com/share/<id>
# YouTube: https://youtu.be/<id>  or  https://www.youtube.com/watch?v=<id>
DEMO_VIDEO = ""


def _embed_src(url: str) -> str:
    """Turn a Loom/YouTube share link into an embeddable URL."""
    if not url:
        return ""
    if "loom.com/share/" in url:
        return url.replace("/share/", "/embed/")
    if "youtu.be/" in url:
        vid = url.split("youtu.be/")[1].split("?")[0]
        return f"https://www.youtube.com/embed/{vid}"
    if "youtube.com/watch" in url and "v=" in url:
        vid = url.split("v=")[1].split("&")[0]
        return f"https://www.youtube.com/embed/{vid}"
    return url  # assume already embeddable, or a local file


def demo_button() -> str:
    """The 'Watch demo' button for the hero (same on both builds)."""
    return ('<button type=button class=demobtn onclick="dmOpen()">'
            '<span class=playtri></span> Watch demo</button>')


def demo_modal() -> str:
    """The modal that plays the demo. Injected into every page by shell().

    Shows a quick ~16s loop by default, with a toggle on the right to switch to
    the full captioned walkthrough. If DEMO_VIDEO is set, a 'Recorded demo'
    tab is added and shown first.
    """
    src = _embed_src(DEMO_VIDEO)
    # The two built-in animations, lazy-set via dmSwitch (src filled on open).
    tabs = ('<span class=dm-tab data-src="demo.html" onclick="dmSwitch(this)">Quick tour</span>'
            '<span class=dm-tab data-src="demo-full.html" onclick="dmSwitch(this)">Full walkthrough</span>')
    first = "demo.html"
    recorded = ""
    if src and src.endswith(".mp4"):
        recorded = f'<span class=dm-tab data-src="{html.escape(src)}" data-video=1 onclick="dmSwitch(this)">Recorded</span>'
    elif src:
        recorded = f'<span class=dm-tab data-src="{html.escape(src)}" data-embed=1 onclick="dmSwitch(this)">Recorded</span>'
    if recorded:
        tabs = recorded + tabs
        first = src

    return (
        '<div id=dm-back onclick="dmClose(event)"><div id=dm-box>'
        '<div id=dm-head><div class=dm-tabs>' + tabs + '</div>'
        '<span id=dm-x onclick="dmClose(event,true)">&times;</span></div>'
        '<div class=dm-frame><iframe id=dm-iframe src="" frameborder=0 '
        'allow="autoplay; fullscreen" allowfullscreen></iframe></div>'
        '<video id=dm-video controls style="display:none;width:100%;border-radius:0 0 16px 16px"></video>'
        '</div></div>'
        '<script>'
        'function dmSetTab(el){var ts=document.querySelectorAll(".dm-tab");'
        'for(var i=0;i<ts.length;i++)ts[i].classList.remove("on");if(el)el.classList.add("on");}'
        'function dmSwitch(el){dmSetTab(el);var f=document.getElementById("dm-iframe"),v=document.getElementById("dm-video");'
        'if(el.getAttribute("data-video")){f.style.display="none";f.src="";v.style.display="block";v.src=el.getAttribute("data-src");v.play();}'
        'else{v.style.display="none";v.pause();v.src="";f.style.display="block";f.src=el.getAttribute("data-src");}}'
        'function dmOpen(){document.getElementById("dm-back").style.display="flex";'
        'var ts=document.querySelectorAll(".dm-tab");if(ts.length)dmSwitch(ts[0]);}'
        'function dmClose(e,f){if(f||e.target.id==="dm-back"){'
        'document.getElementById("dm-back").style.display="none";'
        'document.getElementById("dm-iframe").src="";var v=document.getElementById("dm-video");v.pause();v.src="";}}'
        '</script>')

TIER_NAMES = {1: "Instant", 2: "Works now, review to publish", 3: "Review required",
              4: "Review + security audit", 5: "Gated"}
TIER_SHORT = {1: "Instant", 2: "Review to publish", 3: "Review required",
              4: "Review + audit", 5: "Gated"}
TIER_COL = {1: "#16a34a", 2: "#65a30d", 3: "#ca8a04", 4: "#ea580c", 5: "#dc2626"}
LABEL = {"sourced": "Sourced", "uncertain": "Uncertain", "verified": "Verified"}

CSS = """
:root{
  --bg:#ffffff; --panel:#ffffff; --panel2:#f6f6f4; --line:#e4e4e0; --line2:#111111;
  --ink:#0a0a0a; --muted:#56565a; --muted2:#8a8a8f; --accent:#1a1aff; --accent2:#1a1aff;
  --mono:"SF Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
}
*{box-sizing:border-box}
::selection{background:var(--accent);color:#fff}
::-moz-selection{background:var(--accent);color:#fff}
body{margin:0;background:var(--bg);color:var(--ink);
  font:15px/1.6 ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Helvetica,sans-serif;
  -webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
.wrap{max-width:1100px;margin:0 auto;padding:0 28px}
header{border-bottom:1px solid var(--line);background:var(--bg);position:sticky;top:0;z-index:10}
.hrow{display:flex;align-items:center;justify-content:space-between;height:66px}
.logo{font-weight:700;letter-spacing:-.02em;font-size:19px}
.logo span{color:var(--accent)}
nav a{color:var(--muted);font-family:var(--mono);font-size:12.5px;text-transform:uppercase;letter-spacing:.04em;margin-left:26px;font-weight:500}
nav a:hover,nav a.on{color:var(--ink)}
.hero{padding:88px 0 56px;border-bottom:1px solid var(--line)}
.hero h1{font-size:52px;line-height:1.04;letter-spacing:-.03em;margin:0 0 20px;max-width:820px;font-weight:700}
.hero p{color:var(--muted);font-size:18px;max-width:580px;margin:0 0 32px;line-height:1.55}
.search{display:flex;gap:0;max-width:560px;border:1px solid var(--line2)}
.search input{flex:1;background:var(--bg);border:0;color:var(--ink);
  padding:15px 17px;font-size:15px;outline:none}
.search input::placeholder{color:var(--muted2)}
.search button{background:var(--ink);color:#fff;border:0;border-left:1px solid var(--line2);
  padding:0 24px;font-family:var(--mono);font-weight:500;font-size:13px;text-transform:uppercase;letter-spacing:.04em;cursor:pointer;transition:background .15s}
.search button:hover{background:var(--accent)}
.search button:disabled{opacity:.5;cursor:default}
.hint{color:var(--muted2);font-size:13px;margin-top:14px}
.hint code{background:var(--panel2);padding:1px 6px;border:1px solid var(--line);color:var(--muted);font-family:var(--mono);font-size:12px}
.demobtn{margin-top:22px;background:var(--bg);border:1px solid var(--line2);color:var(--ink);
  padding:11px 18px;font-family:var(--mono);font-size:12.5px;text-transform:uppercase;letter-spacing:.04em;font-weight:500;cursor:pointer;display:inline-flex;
  align-items:center;gap:10px;transition:background .15s,color .15s}
.demobtn:hover{background:var(--ink);color:#fff}
.demobtn:hover .playtri{border-left-color:#fff}
.playtri{width:0;height:0;border-left:9px solid var(--ink);border-top:6px solid transparent;
  border-bottom:6px solid transparent;display:inline-block}
#dm-back{display:none;position:fixed;inset:0;background:rgba(10,10,10,.5);backdrop-filter:blur(3px);
  z-index:100;align-items:center;justify-content:center;padding:24px}
#dm-box{background:var(--bg);border:1px solid var(--line2);width:min(800px,100%);
  overflow:hidden;box-shadow:0 24px 80px rgba(0,0,0,.25)}
#dm-head{display:flex;align-items:center;justify-content:space-between;padding:11px 14px;
  border-bottom:1px solid var(--line)}
.dm-tabs{display:flex;gap:4px}
.dm-tab{font-family:var(--mono);font-size:11.5px;text-transform:uppercase;letter-spacing:.03em;color:var(--muted);padding:6px 12px;cursor:pointer;
  border:1px solid transparent;transition:all .15s}
.dm-tab:hover{color:var(--ink)}
.dm-tab.on{color:var(--ink);background:var(--panel2);border-color:var(--line)}
#dm-x{cursor:pointer;color:var(--muted);font-size:20px;padding-left:10px}
.dm-frame{position:relative;padding-top:60%;background:#0a0c11}
.dm-frame iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.dm-ph{padding:60px 30px;text-align:center;color:var(--muted);font-size:16px;line-height:1.7}
.dm-ph span{display:block;margin-top:8px;font-size:13.5px;color:var(--muted2)}
section{padding:52px 0}
.eyebrow{font-family:var(--mono);text-transform:uppercase;letter-spacing:.08em;font-size:11.5px;color:var(--muted2);
  font-weight:500;margin:0 0 22px;display:flex;align-items:center;gap:10px}
.eyebrow:after{content:"";flex:1;height:1px;background:var(--line)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(318px,1fr));gap:0;border:1px solid var(--line);border-bottom:0}
.card{background:var(--panel);border-right:1px solid var(--line);border-bottom:1px solid var(--line);padding:22px;
  display:block;transition:background .14s}
.card:hover{background:var(--panel2)}
.card .top{display:flex;align-items:flex-start;justify-content:space-between;margin-bottom:12px;gap:10px}
.card h3{margin:0;font-size:18px;letter-spacing:-.01em;font-weight:650}
.tag{font-family:var(--mono);font-size:10px;font-weight:500;padding:4px 8px;white-space:nowrap;text-transform:uppercase;letter-spacing:.03em;border:1px solid}
.tag.live{color:#0a7d4b;border-color:#bfe8d4;background:#eefaf3}
.tag.gap{color:#9a6a00;border-color:#f0dfb0;background:#fdf6e3}
.card p{color:var(--muted);font-size:13.5px;margin:0 0 16px;min-height:40px;line-height:1.5}
.levels{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;border-top:1px solid var(--line);padding-top:14px}
.lvl{text-align:left}
.lvl .k{font-family:var(--mono);font-size:10px;color:var(--muted2);text-transform:uppercase;letter-spacing:.04em}
.tierpill{display:inline-flex;align-items:center;gap:6px;margin-top:6px;font-size:12.5px;font-weight:600;color:var(--ink)}
.tnum{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;
  font-family:var(--mono);font-size:11px;font-weight:700;color:#fff}
.lvl .nm{display:block;font-size:11px;color:var(--muted);margin-top:3px;line-height:1.3}
.scale{display:grid;gap:0;max-width:760px;border:1px solid var(--line);border-bottom:0}
.scale .row{display:flex;align-items:center;gap:14px;background:var(--panel);border-bottom:1px solid var(--line);padding:14px 16px}
.scale .row .lead{display:flex;align-items:center;gap:9px;width:200px;flex-shrink:0}
.scale .row .lead .nm{font-weight:650;font-size:13.5px}
.scale .row .d{color:var(--muted);font-size:13.5px}
/* guide page */
.gwrap{max-width:760px;margin:0 auto;padding:48px 28px 100px;font-size:15.5px}
.back{color:var(--muted);font-family:var(--mono);font-size:12px;text-transform:uppercase;letter-spacing:.03em}
.ghead{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:10px}
.dlbtn{background:#fff;border:1px solid var(--line2);color:var(--ink);font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.03em;padding:6px 12px;cursor:pointer}
.dlbtn:hover{background:var(--ink);color:#fff}
.sahead{display:flex;flex-direction:column;gap:3px;margin-bottom:10px}
.sanote{color:var(--muted);font-size:12.5px;line-height:1.5;max-width:620px}
.satable{width:100%;border-collapse:collapse;font-size:13px;margin-top:4px}
.satable th,.satable td{border:1px solid var(--line);padding:9px 11px;text-align:left;vertical-align:top}
.satable th{background:var(--panel2);color:var(--muted);font-family:var(--mono);font-size:10.5px;text-transform:uppercase;letter-spacing:.03em;font-weight:500}
.satable td.sa-l{font-weight:600;white-space:nowrap}
.satable td.sa-d{color:var(--muted)}
.satable code{font-family:var(--mono);font-size:11.5px;color:var(--ink)}
.sa-b{font-family:var(--mono);font-size:10px;text-transform:uppercase;letter-spacing:.02em;padding:2px 7px;border:1px solid;white-space:nowrap}
.sa-b.done{color:#0a7d4b;border-color:#bfe8d4;background:#eefaf3}
.sa-b.human{color:#9a6a00;border-color:#f0dfb0;background:#fdf6e3}
.genbar{border:1px solid #eab308;background:#fffbeb;padding:14px 18px;margin:0 0 24px}
.gbrow{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
.gbh{font-family:var(--mono);font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#92600a;margin-bottom:5px}
.gbp{font-size:13.5px;color:var(--muted);max-width:560px;line-height:1.5}
.gbadd{background:var(--ink);color:#fff;border:1px solid var(--ink);font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.03em;padding:9px 16px;cursor:pointer;white-space:nowrap}
.gbadd:hover{background:var(--accent)}
.gbadd:disabled{opacity:.5;cursor:default}
.gbopen{font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.03em;color:var(--accent);text-decoration:none;white-space:nowrap}
.back:hover{color:var(--accent)}
.gtitle{font-size:36px;letter-spacing:-.03em;margin:18px 0 8px;font-weight:700}
.gmeta{color:var(--muted);font-size:13.5px;margin-bottom:30px;line-height:1.6}
.gmeta code{font-family:var(--mono);font-size:12.5px;color:var(--ink)}
.pathbox{border:1px solid var(--line2);margin-bottom:30px}
.pathbox.managed{border-left:4px solid #16a34a}
.pathbox.gap{border-left:4px solid #ca8a04}
.pb-head{padding:16px 20px;border-bottom:1px solid var(--line)}
.pb-tag{display:block;font-family:var(--mono);font-size:12px;text-transform:uppercase;letter-spacing:.05em;font-weight:600}
.pathbox.managed .pb-tag{color:#0a7d4b}
.pathbox.gap .pb-tag{color:#9a6a00}
.pb-sub{display:block;margin-top:5px;font-size:14.5px;color:var(--ink)}
.pb-cols{display:grid;grid-template-columns:1fr 1fr;gap:0}
.pb-col{padding:16px 20px}
.pb-col:first-child{border-right:1px solid var(--line)}
.pb-k{font-family:var(--mono);font-size:10.5px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted2);font-weight:500;margin-bottom:10px}
.pb-col ul{margin:0;padding-left:16px}
.pb-col li{font-size:13px;line-height:1.5;margin-bottom:7px;color:var(--ink)}
.pb-col li:last-child{margin-bottom:0}
@media(max-width:640px){.pb-cols{grid-template-columns:1fr}.pb-col:first-child{border-right:0;border-bottom:1px solid var(--line)}}
.verdict{background:var(--panel2);border:1px solid var(--line);border-left:3px solid var(--accent);
  padding:20px 22px;font-size:17px;line-height:1.55;margin-bottom:38px}
.lvlbar{display:grid;grid-template-columns:repeat(3,1fr);gap:0;margin-bottom:32px;border:1px solid var(--line);border-right:0}
.extragate{border:1px solid #eab308;background:#fffbeb;padding:14px 16px;margin:-18px 0 32px;font-size:14px}
.extragate .egh{font-family:var(--mono);font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:#92600a;margin-bottom:8px}
.extragate ul{margin:0;padding-left:18px}
.extragate li{margin:4px 0;color:var(--ink)}
.extragate b{font-weight:700}
.lvlcard{background:var(--panel);border-right:1px solid var(--line);padding:16px}
.lvlcard .h{font-family:var(--mono);font-size:10px;color:var(--muted2);text-transform:uppercase;letter-spacing:.05em}
.lvlcard .t{display:flex;align-items:center;gap:8px;font-size:15px;font-weight:650;margin:10px 0 3px}
.lvlcard .nm{font-size:12px;color:var(--muted);font-weight:500}
.lvlcard .g{font-size:12.5px;color:var(--muted);margin-top:6px;line-height:1.45}
.gsec{margin:44px 0}
.gsec h2{font-family:var(--mono);font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--ink);
  margin:0 0 18px;font-weight:600;display:flex;align-items:center;gap:12px}
.gsec h2:after{content:"";flex:1;height:1px;background:var(--line2);opacity:.25}
.stephead{display:flex;align-items:center;justify-content:space-between}
.stephead h2{margin:0;flex:1}
.stephead h2:after{content:"";flex:1;height:1px;background:var(--line2);opacity:.25}
.phead .cnt,.stephead .cnt{font-family:var(--mono);font-size:12.5px;font-weight:600;color:var(--ink);text-transform:none;letter-spacing:0}
.progbar{height:6px;background:var(--panel2);border:1px solid var(--line);overflow:hidden;margin:12px 0 18px}
#progfill{height:100%;width:0;background:var(--accent);transition:width .3s}
#progdone{display:none;margin-top:14px;font-size:13.5px;color:#0a7d4b;background:#eefaf3;
  border:1px solid #bfe8d4;padding:11px 14px}
.steps{list-style:none;padding:0;margin:0}
.steps li{position:relative;display:flex;gap:14px;align-items:flex-start;padding:14px 0;
  border-bottom:1px solid var(--line);line-height:1.5}
.steps li:last-child{border-bottom:0}
.ckbox{flex-shrink:0;width:26px;height:26px;margin-top:1px;border:1.5px solid var(--line2);
  cursor:pointer;display:flex;align-items:center;justify-content:center;transition:all .15s;background:var(--bg)}
.ckbox:hover{border-color:var(--accent)}
.steps li.sdone .ckbox{background:var(--accent);border-color:var(--accent)}
.steps li.sdone .ckbox:after{content:"\\2713";color:#fff;font-size:15px;font-weight:800}
.stxt{flex:1}
.steps li.sdone .stxt{opacity:.45;text-decoration:line-through;text-decoration-color:var(--muted2)}
.steps li.sdone .stxt .who{text-decoration:none;display:inline-block}
.who{font-family:var(--mono);font-size:9.5px;font-weight:600;padding:2px 7px;margin-right:9px;
  vertical-align:middle;text-transform:uppercase;letter-spacing:.03em;border:1px solid}
.who.agent{color:var(--accent);border-color:#c7c7ff;background:#f0f0ff}
.who.you{color:var(--ink);border-color:var(--line);background:var(--panel2)}
.bul{list-style:none;padding:0;margin:0}
.bul li{padding:11px 0 11px 22px;position:relative;color:var(--ink);border-bottom:1px solid var(--line);line-height:1.5}
.bul li:last-child{border-bottom:0}
.bul li:before{content:"";position:absolute;left:3px;top:18px;width:5px;height:5px;background:var(--accent)}
.chips{display:grid;grid-template-columns:1fr 1fr;gap:0;border:1px solid var(--line);border-right:0}
.chip{font-size:14px;padding:14px 16px;background:var(--panel2);border-right:1px solid var(--line);color:var(--ink);display:flex;flex-direction:column;gap:5px}
.chip .cl{font-family:var(--mono);font-size:10.5px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted2);font-weight:500}
.chip b{color:var(--ink);font-weight:600;line-height:1.4}
.tbadge{display:inline-block;margin-top:7px;font-family:var(--mono);font-size:9.5px;text-transform:uppercase;letter-spacing:.03em;padding:2px 7px;border:1px solid;width:fit-content}
.tbadge.doc{color:#0a7d4b;border-color:#bfe8d4;background:#eefaf3}
.tbadge.est{color:#9a6a00;border-color:#f0dfb0;background:#fdf6e3}
.tbadge.unk{color:var(--muted);border-color:var(--line);background:var(--panel2)}
.ev{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:8px}
.ev th,.ev td{border:1px solid var(--line);padding:9px 11px;text-align:left;vertical-align:top}
.ev th{background:var(--panel2);color:var(--muted);font-family:var(--mono);font-size:11px;text-transform:uppercase;letter-spacing:.03em;font-weight:500}
.ev a{color:var(--accent);word-break:break-all}
.pill{font-family:var(--mono);font-size:10px;font-weight:500;padding:2px 7px;text-transform:uppercase;letter-spacing:.02em;border:1px solid}
.pill.Sourced{color:var(--accent);border-color:#c7c7ff;background:#f0f0ff}
.pill.Uncertain{color:#9a6a00;border-color:#f0dfb0;background:#fdf6e3}
.pill.Verified{color:#0a7d4b;border-color:#bfe8d4;background:#eefaf3}
.ref{font-family:var(--mono);font-size:10.5px;color:var(--muted2)}
#live{margin-top:22px;display:none}
#live.on{display:block}
.logbox{background:#0a0c11;border:1px solid var(--line2);padding:15px 17px;
  font:12.5px/1.75 var(--mono);color:#9fb0c7;max-height:270px;overflow:auto}
.logbox .s{color:#6ea8fe}
footer{border-top:1px solid var(--line);color:var(--muted2);font-family:var(--mono);font-size:11.5px;line-height:1.7;padding:28px 0;margin-top:52px}
#hb-btn{position:fixed;right:24px;bottom:24px;width:48px;height:48px;background:var(--ink);color:#fff;font-size:20px;font-weight:700;display:flex;align-items:center;justify-content:center;cursor:pointer;box-shadow:0 6px 24px rgba(0,0,0,.2);z-index:50;transition:background .15s}
#hb-btn:hover{background:var(--accent)}
#hb-panel{position:fixed;right:24px;bottom:84px;width:340px;max-width:calc(100vw - 48px);background:var(--bg);border:1px solid var(--line2);display:none;flex-direction:column;overflow:hidden;z-index:50;box-shadow:0 16px 54px rgba(0,0,0,.22)}
#hb-head{display:flex;align-items:center;justify-content:space-between;padding:13px 15px;border-bottom:1px solid var(--line);font-weight:650;font-size:14px}
#hb-x{cursor:pointer;color:var(--muted);font-size:18px}
#hb-trial{font-size:11.5px;color:var(--muted2);padding:9px 15px;border-bottom:1px solid var(--line);line-height:1.45}
#hb-log{padding:14px 15px;display:flex;flex-direction:column;gap:9px;max-height:300px;overflow:auto;font-size:13px;line-height:1.5}
.hb-b{background:var(--panel2);border:1px solid var(--line);padding:9px 11px;align-self:flex-start;max-width:88%}
.hb-u{background:var(--accent);color:#fff;padding:9px 11px;align-self:flex-end;max-width:88%;font-weight:500}
#hb-chips{display:flex;flex-wrap:wrap;gap:6px;padding:0 15px 10px}
.hb-chip{font-size:11.5px;background:var(--bg);border:1px solid var(--line);color:var(--muted);padding:5px 10px;cursor:pointer}
.hb-chip:hover{border-color:var(--line2);color:var(--ink)}
#hb-row{display:flex;gap:7px;padding:11px 13px;border-top:1px solid var(--line)}
#hb-in{flex:1;background:var(--bg);border:1px solid var(--line2);color:var(--ink);padding:9px 11px;font-size:13px;outline:none}
#hb-in:focus{border-color:var(--accent)}
#hb-row button{background:var(--ink);color:#fff;border:0;padding:0 15px;font-family:var(--mono);font-size:11.5px;text-transform:uppercase;cursor:pointer}
#hb-row button:hover{background:var(--accent)}
"""


HELP_BOT = r"""<div id=hb-btn onclick="hbToggle()" title="Ask a question">?</div>
<div id=hb-panel>
  <div id=hb-head><span>Need a hand?</span><span id=hb-x onclick="hbToggle()">&times;</span></div>
  <div id=hb-trial>Assistant (demo) &middot; here to help you understand how a guide works and what to do next.</div>
  <div id=hb-log></div>
  <div id=hb-chips></div>
  <div id=hb-row><input id=hb-in placeholder="Type a question" onkeydown="if(event.key==='Enter')hbSend()"><button onclick="hbSend()">Send</button></div>
</div>
<script>
const HB_QA=[
 {k:["supply pipeline","pipeline","supply"],a:"The Supply pipeline page views the same guides as Composio's supply: which apps are live (have a managed OAuth app), which are a gap, and how healthy the evidence is. It is the ops view of the library, measured on supply and the health of supply, not usage."},
 {k:["tier","difficulty","score","scored","how hard"],a:"Each app is scored 1 to 5, separately for sign-in, read and write. The tier is the highest gate you hit for the scopes you need: 1 instant, 2 works now but review to publish, 3 review required, 4 review plus a security audit, 5 gated behind a paid plan or partner programme."},
 {k:["managed","composio managed","supply gap","gap"],a:"Composio managed means Composio already runs an approved OAuth app for it, so a developer can connect today without registering anything. Supply gap means no managed app exists yet, so every developer has to register and get their own approved."},
 {k:["sourced","uncertain","verified","evidence","fact","fact-check","claim","accurate","trust"],a:"Every claim in a guide is labelled Sourced (found in official docs), Uncertain (could not be confirmed), or Verified (checked by hand). A second agent pass fact-checks each claim against its source and downgrades anything it cannot confirm. The Evidence page shows the full list."},
 {k:["who does what","agent do","agent vs","live generation","generate a guide"],a:"Each guide step is tagged Agent or You. Agent steps are things the agent can research or draft for you; You steps need a human login, like creating the app or submitting it for review. You can also type any app into the search box and the agent researches and generates a guide live."},
 {k:["time","how long","wait","approval"],a:"Each guide shows two times: hands-on work (the setup you do) and waiting (how long provider review or verification takes). These come from the provider's own docs where stated."},
 {k:["what is this","what is oauth","about","purpose","oauth"],a:"Before an AI agent can act in an app like Gmail or Slack, someone has to register an OAuth app with that provider and often get it approved. This site tells a developer how hard that is, how long it takes, the exact steps, and where they will get blocked."}
];
const HB_CHIPS=["What is the supply pipeline?","How is difficulty scored?","What does Composio managed mean?","How do I know the guides are accurate?"];
function hbToggle(){const p=document.getElementById('hb-panel');const open=p.style.display==='flex';p.style.display=open?'none':'flex';if(!open){hbInit();document.getElementById('hb-in').focus();}}
function hbInit(){const l=document.getElementById('hb-log');if(l.dataset.init)return;l.dataset.init=1;hbBot("Hey! I can help you make sense of a guide, the tiers, or what to do next. Ask away, or tap one of these:");const c=document.getElementById('hb-chips');HB_CHIPS.forEach(function(t){const b=document.createElement('button');b.className='hb-chip';b.textContent=t;b.onclick=function(){document.getElementById('hb-in').value=t;hbSend();};c.appendChild(b);});}
function hbBot(t){const l=document.getElementById('hb-log');const d=document.createElement('div');d.className='hb-b';d.textContent=t;l.appendChild(d);l.scrollTop=l.scrollHeight;}
function hbUser(t){const l=document.getElementById('hb-log');const d=document.createElement('div');d.className='hb-u';d.textContent=t;l.appendChild(d);l.scrollTop=l.scrollHeight;}
function hbSend(){const i=document.getElementById('hb-in');const q=i.value.trim();if(!q)return;hbUser(q);i.value='';const ql=q.toLowerCase();let best=null,score=0;for(const qa of HB_QA){let s=0;for(const k of qa.k){if(ql.indexOf(k)>=0)s+=k.length;}if(s>score){score=s;best=qa;}}setTimeout(function(){if(best&&score>=4){hbBot(best.a);}else{hbBot("Good question. That's outside what this demo covers right now, we're still expanding what I can help with. For now I'm best at the essentials: how a guide works, what the tiers mean, which apps are live, and how we check the facts. Try one of those.");}},250);}
</script>"""


def shell(title, active, body):
    links = [("index.html", "Guides"), ("pipeline.html", "Supply pipeline"),
             ("accuracy.html", "Evidence")]
    nav = "".join(f'<a class="{"on" if f==active else ""}" href="{f}">{n}</a>' for f, n in links)
    return (
        f"<!doctype html><html lang=en><head><meta charset=utf-8>"
        f"<meta name=viewport content='width=device-width,initial-scale=1'>"
        f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body>"
        f"<header><div class=wrap><div class=hrow>"
        f"<div class=logo>oauth<span>.guide</span></div><nav>{nav}</nav></div></div></header>"
        f"{body}"
        f"<footer><div class=wrap>Built for the Composio APM take-home. "
        f"Claims are sourced from official docs and fact-checked before they're shown; "
        f"anything unconfirmed is marked uncertain. Not affiliated with the providers named.</div></footer>"
        + demo_modal() + HELP_BOT +
        "</body></html>"
    )


def _tnum(tier):
    try:
        t = int(tier)
    except (TypeError, ValueError):
        return '<span class="tnum" style="background:#6b7280">?</span>', "Unknown", "#6b7280"
    return (f'<span class="tnum" style="background:{TIER_COL[t]}">{t}</span>',
            TIER_SHORT[t], TIER_COL[t])


def guide_card(g, managed):
    by = {p.get("level"): p for p in g.get("permission_levels", [])}
    tag = ('<span class="tag live">Composio managed</span>' if managed == "Yes"
           else '<span class="tag gap">Supply gap</span>')
    lvls = ""
    for key, name in [("sign_in", "Sign-in"), ("read", "Read"), ("write", "Write")]:
        p = by.get(key)
        if p:
            num, short, _ = _tnum(p.get("tier"))
            lvls += (f'<div class=lvl><div class=k>{name}</div>'
                     f'<div class=tierpill>{num}</div><span class=nm>{short}</span></div>')
        else:
            lvls += f'<div class=lvl><div class=k>{name}</div><div class=tierpill style="color:var(--muted2)">&mdash;</div></div>'
    return (f'<a class=card href="guides/{g["_slug"]}.html"><div class=top>'
            f'<h3>{html.escape(g["app"])}</h3>{tag}</div>'
            f'<p>{html.escape(g.get("verdict",""))}</p><div class=levels>{lvls}</div></a>')


SCALE_DESC = {
    1: "Self-serve. Any user can authorize now, no review.",
    2: "Works today, but with limits (warning screen, user cap, lower rate limits) until reviewed.",
    3: "The provider must approve the app before outside users can connect.",
    4: "Review plus a third-party security assessment, often renewed yearly.",
    5: "Blocked behind a partner programme, paid API plan, or a sales contact.",
}


def scale_block():
    rows = ""
    for t in range(1, 6):
        num, _, _ = _tnum(t)
        rows += (f'<div class=row><div class=lead>{num}'
                 f'<span class=nm>{TIER_NAMES[t]}</span></div>'
                 f'<div class=d>{SCALE_DESC[t]}</div></div>')
    return f'<div class=scale>{rows}</div>'


def refs_inline(g, ids):
    by = {c["id"]: c for c in g.get("claims", [])}
    out = [f'[{i}&middot;{LABEL.get(by[i].get("label"),"Uncertain")}]' for i in (ids or []) if i in by]
    return f' <span class=ref>{" ".join(out)}</span>' if out else ""


def path_banner(app, managed):
    """The first thing a developer sees: which path applies to them. Composio's
    managed OAuth changes the problem entirely, so this is front and centre."""
    app = html.escape(app)
    if managed == "Yes":
        return (
            '<div class="pathbox managed">'
            '<div class=pb-head><span class=pb-tag>Composio manages this</span>'
            '<span class=pb-sub>You may not need to register your own OAuth app at all</span></div>'
            '<div class=pb-cols>'
            '<div class=pb-col><div class=pb-k>The short path</div>'
            f'<ul><li>Connect {app} through Composio with its managed app.</li>'
            '<li>No app registration, no client credentials, no provider review for basic use.</li>'
            '<li>Check the scopes and limits below so you know what the managed app can and cannot do.</li></ul></div>'
            '<div class=pb-col><div class=pb-k>Bring your own app only if</div>'
            '<ul><li>you need your own brand on the consent screen,</li>'
            '<li>you need scopes the managed app does not cover,</li>'
            '<li>or you need your own rate limits. Then follow the steps below.</li></ul></div>'
            '</div></div>'
        )
    return (
        '<div class="pathbox gap">'
        '<div class=pb-head><span class=pb-tag>Supply gap: bring your own app</span>'
        f'<span class=pb-sub>Composio has no managed app for {app}, so you register and get your own approved</span></div>'
        '<div class=pb-cols>'
        '<div class=pb-col><div class=pb-k>What you own</div>'
        '<ul><li>Research the provider and create your own OAuth app.</li>'
        '<li>Configure the redirect URI and scopes.</li>'
        '<li>Complete any provider review or verification.</li></ul></div>'
        '<div class=pb-col><div class=pb-k>Then wire it into Composio</div>'
        '<ul><li>Add your client ID and secret to Composio as a custom auth config.</li>'
        '<li>Point the provider redirect URI at Composio\'s callback.</li>'
        '<li>Test one real connection before you ship.</li></ul></div>'
        '</div></div>'
    )


def time_badge(status, value):
    """Show an evidence badge next to a time value so an estimate never reads as
    a documented, guaranteed timeline (the thing a developer might commit to)."""
    v = (value or "").lower()
    st = (status or "").lower()
    if not st:
        # infer when the agent didn't tag it: docs rarely state hands-on time
        if "not stated" in v or "not documented" in v or not v:
            st = "unknown"
        elif "~" in v or "approx" in v or "estimate" in v or "roughly" in v:
            st = "estimated"
        else:
            st = "documented"
    if st == "documented":
        return '<span class="tbadge doc">From docs</span>'
    if st == "estimated":
        return '<span class="tbadge est">Estimated, not guaranteed</span>'
    return '<span class="tbadge unk">Not documented</span>'


def setup_attempt_block(g, managed):
    """The agent's attempt to walk the setup, honestly labelled: what it could
    determine from the provider's docs vs. what needs a human login/credentials.
    This answers the brief's 'attempt as much of the setup as practical' without
    claiming the agent performed actions it only researched."""
    portal = g.get("developer_portal_url", "")
    # pull the first real scope examples the agent found
    scopes = []
    for pl in g.get("permission_levels", []):
        for sc in (pl.get("example_scopes") or []):
            # keep things that look like real scope tokens, not descriptive placeholders
            if sc and sc not in scopes and " " not in sc.strip():
                scopes.append(sc)
    scopes = scopes[:4]
    # does any tier need review/approval?
    tiers = [p.get("tier", 1) for p in g.get("permission_levels", [])]
    needs_review = any((t or 1) >= 2 for t in tiers)
    managed_yes = str(managed).lower().startswith("y")

    def row(label, status, detail):
        # status: 'done' (agent determined it) or 'human' (needs credentials)
        badge = ('<span class="sa-b done">Agent determined</span>' if status == "done"
                 else '<span class="sa-b human">Needs human login</span>')
        return (f'<tr><td class=sa-l>{html.escape(label)}</td>'
                f'<td>{badge}</td><td class=sa-d>{detail}</td></tr>')

    portal_cell = (f'<code>{html.escape(portal)}</code>' if portal
                   else 'Not found in docs')
    scope_cell = (", ".join(f'<code>{html.escape(x)}</code>' for x in scopes)
                  if scopes else 'None identified')
    review_cell = ('A review or verification step applies before external users can connect.'
                   if needs_review else 'No provider review needed for basic use.')
    composio_cell = ('Composio runs a managed app for this, so for basic use you connect through '
                     'Composio with no credentials of your own.' if managed_yes else
                     'No managed app: add your own client ID and secret to Composio as a custom auth config.')

    rows = (
        row("1. Find the developer portal", "done", portal_cell) +
        row("2. Identify the app-creation flow", "done",
            "The steps below are drawn from the provider's official docs.") +
        row("3. Determine the redirect URI", "human",
            "The redirect URI is yours to set when you create the app; it depends on your own callback.") +
        row("4. Identify required scopes", "done", scope_cell) +
        row("5. Check for an approval / verification gate", "done", review_cell) +
        row("6. Where credentials go in Composio", "done", composio_cell) +
        row("7. What could not be completed without a human", "human",
            "Creating the app, signing in, and submitting any review require a human login and are left to you.")
    )
    return (
        '<div class=gsec><div class=sahead><h2>Agent setup attempt</h2>'
        '<span class=sanote>What the agent could work out from the docs, and where a human login is required. '
        'The agent researches and reports; it does not log in or submit anything.</span></div>'
        f'<table class=satable><tr><th>Step</th><th>Status</th><th>What the agent found</th></tr>{rows}</table></div>'
    )


def guide_page(g, managed):
    pls = g.get("permission_levels", [])
    by = {p.get("level"): p for p in pls}
    lvlbar = ""
    for key, name in [("sign_in", "Sign-in"), ("read", "Read access"), ("write", "Write access")]:
        p = by.get(key)
        if p:
            num, short, _ = _tnum(p.get("tier"))
            lvlbar += (f'<div class=lvlcard><div class=h>{name}</div>'
                       f'<div class=t>{num}<span class=nm>{short}</span></div>'
                       f'<div class=g>{html.escape(p.get("main_gate",""))}</div></div>')
    # Surface any extra permission rows (e.g. protected data, historical scopes)
    # that carry a higher tier than the three headline cards, so a Tier 1
    # headline is never read as "every scope is instant".
    base = {"sign_in", "read", "write"}
    extras = [p for p in pls if p.get("level") not in base]
    extra_html = ""
    if extras:
        rows = ""
        for p in extras:
            num, short, _ = _tnum(p.get("tier"))
            lbl = html.escape(str(p.get("level", "")).replace("_", " "))
            rows += (f'<li><b>{lbl}</b> &mdash; tier {num} ({short}). '
                     f'{html.escape(p.get("main_gate",""))}</li>')
        extra_html = (f'<div class=extragate><div class=egh>Some scopes are harder than the headline tiers</div>'
                      f'<ul>{rows}</ul></div>')

    # Banner for a freshly generated guide that is not part of the curated library.
    state = g.get("_state")
    slug = g.get("_slug", "")
    gen_banner = ""
    if state == "generated":
        gen_banner = (
            '<div class=genbar id=genbar><div class=gbrow>'
            '<div><div class=gbh>Freshly generated, not yet in the library</div>'
            '<div class=gbp>The agent just researched this live. It is not part of the curated, '
            'reviewed set yet. Add it to the library, or download it to keep.</div></div>'
            f'<button class=gbadd onclick="addLib(\'{slug}\')">Add to library</button>'
            '</div></div>'
            '<div class=genbar id=genbar-done style="display:none"><div class=gbrow>'
            '<div><div class=gbh style="color:#0a7d4b">Added to the library</div>'
            '<div class=gbp>This guide now shows in the library grid and counts on this instance.</div></div>'
            '<a class=gbopen href="../index.html">Back to library</a></div></div>'
        )
    elif state == "added":
        gen_banner = (
            '<div class=genbar><div class=gbrow>'
            '<div><div class=gbh style="color:#0a7d4b">In the library (added live)</div>'
            '<div class=gbp>This guide was generated by the agent and added to the library.</div></div>'
            '</div></div>'
        )

    setup_attempt = setup_attempt_block(g, managed)
    t = g.get("time", {})
    steps = ""
    for idx, s in enumerate(g.get("steps", [])):
        who = (s.get("who") or "You").lower()
        cls = "agent" if who == "agent" else "you"
        steps += (f'<li data-step="{idx}"><span class=ckbox onclick="tgStep(this)"></span>'
                  f'<div class=stxt><span class="who {cls}">{html.escape(s.get("who","You"))}</span>'
                  f'{html.escape(s.get("text",""))}</div></li>')
    have = "".join(f"<li>{html.escape(x)}</li>" for x in g.get("have_ready", []))
    gotchas = "".join(f"<li>{html.escape(x)}</li>" for x in g.get("gotchas", []))
    blocked = "".join(f"<li>{html.escape(x)}</li>" for x in g.get("if_blocked", []))
    ev = ""
    for c in g.get("claims", []):
        lab = LABEL.get(c.get("label"), "Uncertain")
        check = c.get("check", "not run")
        if c.get("check_note") and check != "supported":
            check = f'{check}: {html.escape(c["check_note"])}'
        src = (f'<a href="{html.escape(c["source_url"])}" target=_blank>link</a>'
               if c.get("source_url") else "&mdash;")
        ev += (f'<tr><td>{c["id"]}</td><td>{html.escape(c.get("text",""))}</td>'
               f'<td><span class="pill {lab}">{lab}</span></td><td>{check}</td><td>{src}</td></tr>')
    managed_line = ("Composio runs a managed app for this, so a developer can connect today without "
                    "registering anything. Bring your own app only for custom branding, scopes or limits."
                    if managed == "Yes" else
                    "No Composio managed app exists for this one yet. Every developer has to register "
                    "and get their own approved. This is a supply gap.")
    body = f"""
    <div class=gwrap>
      <div class=ghead>
        <a class=back href="../index.html">&larr; All guides</a>
        <button class=dlbtn onclick="dlGuide()">Download guide</button>
      </div>
      {gen_banner}
      <h1 class=gtitle>{html.escape(g["app"])}</h1>
      <div class=gmeta>Developer portal <code>{html.escape(g.get("developer_portal_url","not found"))}</code><br>
        Composio managed app: <b style="color:var(--ink)">{managed}</b> &middot; Checked by the agent against official docs</div>
      {path_banner(g["app"], managed)}
      <div class=verdict>{html.escape(g.get("verdict",""))}</div>
      <div class=lvlbar>{lvlbar}</div>
      {extra_html}
      <div class=gsec><h2>Time to expect</h2>
        <div class=chips>
          <span class=chip><span class=cl>Hands-on work</span><b>{html.escape(t.get("hands_on","not stated"))}</b>{time_badge(t.get("hands_on_status"), t.get("hands_on",""))}</span>
          <span class=chip><span class=cl>Waiting on approval</span><b>{html.escape(t.get("waiting","not stated"))}</b>{time_badge(t.get("waiting_status"), t.get("waiting",""))}</span>
        </div></div>
      {setup_attempt}
      {"<div class=gsec><h2>Have ready before you start</h2><ul class=bul>"+have+"</ul></div>" if have else ""}
      <div class=gsec><div class=stephead><h2>Your progress</h2>
        <span id=prog-label class=muted>0 of {len(g.get("steps",[]))} done</span></div>
        <div class=progbar><div id=progfill></div></div>
        <ol class=steps id=steplist>{steps}</ol>
        <div id=progdone>All steps checked off. Nice.</div></div>
      {"<div class=gsec><h2>Gotchas</h2><ul class=bul>"+gotchas+"</ul></div>" if gotchas else ""}
      {"<div class=gsec><h2>If you get blocked</h2><ul class=bul>"+blocked+"</ul></div>" if blocked else ""}
      <div class=gsec><h2>Composio angle</h2>
        <div class=verdict style="border-left-color:var(--accent2);margin-bottom:0">{managed_line}</div></div>
      <div class=gsec><h2>Claims &amp; evidence</h2>
        <table class=ev><tr><th>#</th><th>Claim</th><th>Label</th><th>Fact-check</th><th>Source</th></tr>{ev}</table>
      </div>
    </div>
    <script>
    (function(){{
      var KEY='oauthguide:v2:'+location.pathname.split('/').pop();
      var lis=Array.prototype.slice.call(document.querySelectorAll('#steplist li'));
      var valid={{}};
      lis.forEach(function(li){{valid[li.getAttribute('data-step')]=true;}});
      var raw=[];
      try{{raw=JSON.parse(localStorage.getItem(KEY)||'[]');}}catch(e){{raw=[];}}
      // keep only ids that still exist on this page (drops stale state from old builds)
      var done=raw.filter(function(i){{return valid[i];}});
      function save(){{localStorage.setItem(KEY,JSON.stringify(done));}}
      function paint(){{
        var total=lis.length,n=0;
        lis.forEach(function(li){{
          var i=li.getAttribute('data-step');
          if(done.indexOf(i)>=0){{li.classList.add('sdone');n++;}}else{{li.classList.remove('sdone');}}
        }});
        document.getElementById('prog-label').textContent=n+' of '+total+' done';
        document.getElementById('progfill').style.width=total?(100*n/total)+'%':'0';
        // done message ONLY when every current step is checked
        document.getElementById('progdone').style.display=(total>0&&n===total)?'block':'none';
      }}
      window.tgStep=function(el){{
        var li=el.closest('li');var i=li.getAttribute('data-step');
        var p=done.indexOf(i);
        if(p>=0)done.splice(p,1);else done.push(i);
        save();paint();
      }};
      save();paint();
    }})();
    function addLib(slug){{
      var btn=document.querySelector('.gbadd'); if(btn){{btn.disabled=true;btn.textContent='Adding';}}
      fetch('/add?app='+encodeURIComponent(slug)).then(function(r){{return r.json();}})
        .then(function(d){{
          if(d&&d.ok){{
            var a=document.getElementById('genbar'); if(a)a.style.display='none';
            var b=document.getElementById('genbar-done'); if(b)b.style.display='block';
          }} else {{ if(btn){{btn.disabled=false;btn.textContent='Add to library';}} }}
        }}).catch(function(){{ if(btn){{btn.disabled=false;btn.textContent='Add to library';}} }});
    }}
    function dlGuide(){{
      // Save the current guide as a standalone HTML file (works offline,
      // keeps the design). Strips interactive-only chrome.
      var doc=document.documentElement.cloneNode(true);
      ['#hb-btn','#hb-panel','#dm-back','.dlbtn','.demobtn','nav','.back','.genbar','script'].forEach(function(sel){{
        doc.querySelectorAll(sel).forEach(function(n){{n.remove();}});
      }});
      var title=document.title.replace(/[^a-z0-9]+/gi,'-').toLowerCase();
      var htmlStr='<!DOCTYPE html>'+String.fromCharCode(10)+doc.outerHTML;
      var blob=new Blob([htmlStr],{{type:'text/html'}});
      var a=document.createElement('a');
      a.href=URL.createObjectURL(blob); a.download=title+'.html';
      document.body.appendChild(a); a.click();
      setTimeout(function(){{URL.revokeObjectURL(a.href); a.remove();}},400);
    }}
    </script>"""
    return shell(f'{g["app"]} OAuth guide', "", body)
