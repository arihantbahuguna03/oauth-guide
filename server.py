"""Local server for the OAuth guide library + live generation.

    pip install -r requirements.txt
    cp .env.example .env            # add your OpenAI key
    python server.py                # open http://localhost:5000

The home page lists the pre-built guides and has a search box. Submit any app
(even one not in the library) and the agent researches and generates a guide
live, streaming its progress, then shows the finished guide. Everything runs on
your machine; the key never leaves it.
"""

import json
import os
import queue
import sys
import threading
import time
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, Response, request, redirect

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "agent"))

load_dotenv(ROOT / ".env")

import guide_agent as ag          # noqa: E402
import render_html as rh          # noqa: E402

app = Flask(__name__)

# --- Public-demo safety: rate limit + daily cap ------------------------------
# Live generation spends real OpenAI credits, so on a public host we cap it.
# These are deliberately conservative; a developer can still try an app or two.
COOLDOWN_SEC = int(os.getenv("GEN_COOLDOWN_SEC", "30"))      # per IP
DAILY_CAP = int(os.getenv("GEN_DAILY_CAP", "40"))           # across everyone
_last_by_ip = {}
_day = {"date": time.strftime("%Y-%m-%d"), "count": 0}

def _rate_check(ip):
    today = time.strftime("%Y-%m-%d")
    if _day["date"] != today:
        _day["date"] = today; _day["count"] = 0
    if _day["count"] >= DAILY_CAP:
        return "The live demo has hit today's cap. Try the pre-built guides, or come back tomorrow."
    last = _last_by_ip.get(ip, 0)
    if time.time() - last < COOLDOWN_SEC:
        wait = int(COOLDOWN_SEC - (time.time() - last))
        return f"One generation at a time on the demo. Try again in {wait}s."
    return None

def _rate_commit(ip):
    _last_by_ip[ip] = time.time()
    _day["count"] += 1


@app.after_request
def _cors(resp):
    # Allow the public GitHub Pages site to call this backend's live generation.
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp

GUIDES = ROOT / "guides"
DATA = ROOT / "data"


# The four curated, hand-reviewed guides shipped in the repo. Anything else in
# guides/ was generated live; it only counts as "in the library" once a user
# explicitly adds it (sets _added in its JSON).
LIBRARY_SLUGS = {"github", "gmail", "slack", "shopify", "zoom"}


def _in_library(g):
    return g["_slug"] in LIBRARY_SLUGS or bool(g.get("_added"))


def load_guides(library_only=False):
    out = []
    for js in sorted(GUIDES.glob("*.json")):
        g = json.loads(js.read_text())
        g["_slug"] = js.stem
        if library_only and not _in_library(g):
            continue
        out.append(g)
    return out


def managed_of(g):
    return g.get("_managed") or ag.composio_managed(g["app"])


# ---------- home ----------

@app.get("/")
def home():
    guides = load_guides(library_only=True)
    cards = "".join(rh.guide_card(g, managed_of(g)) for g in guides) or \
        "<p style='color:var(--muted)'>No guides yet. Generate one above.</p>"
    hero = """
    <div class=hero><div class=wrap>
      <h1>Know what it takes to get an app's OAuth approved, before you start.</h1>
      <p>Look up any app. Get a guide you can follow and share: how hard it is,
         how long it takes, the exact steps, and where you'll get blocked.</p>
      <form class=search onsubmit="return go(event)">
        <input id=app name=app placeholder="Try Notion, Discord, Linear, anything" autocomplete=off required>
        <button id=btn type=submit>Generate guide</button>
      </form>
      <div class=hint>Not in the library? The agent researches it live from official docs. If the demo has been idle it may take ~30s to wake.</div>
      """+rh.demo_button()+"""
      <div id=live><div class=logbox id=log></div></div>
    </div></div>"""
    lib = f"""
    <section><div class=wrap>
      <p class=eyebrow>Guide library</p>
      <div class=grid>{cards}</div>
    </div></section>
    <section><div class=wrap>
      <p class=eyebrow>How difficulty is scored</p>
      {rh.scale_block()}
      <p class=hint style="margin-top:14px">Tier = the highest gate you hit for the scopes you need,
      rated separately for sign-in, read and write. A gate the agent couldn't confirm is marked
      Uncertain, never guessed lower.</p>
    </div></section>"""
    script = """
    <script>
    function go(e){
      e.preventDefault();
      const app=document.getElementById('app').value.trim(); if(!app)return false;
      const btn=document.getElementById('btn'); btn.disabled=true; btn.textContent='Working…';
      const live=document.getElementById('live'); const log=document.getElementById('log');
      live.classList.add('on'); log.innerHTML='';
      const es=new EventSource('/generate?app='+encodeURIComponent(app));
      es.onmessage=function(ev){
        const d=JSON.parse(ev.data);
        if(d.log){ const line=document.createElement('div');
          if(d.log.startsWith('search')||d.log.startsWith('verify')) line.className='s';
          line.textContent=d.log; log.appendChild(line); log.scrollTop=log.scrollHeight; }
        if(d.done){ es.close(); window.location='/guides/'+d.slug; }
        if(d.error){ es.close(); line=document.createElement('div');
          line.textContent='Error: '+d.error; log.appendChild(line);
          btn.disabled=false; btn.textContent='Generate guide'; }
      };
      return false;
    }
    </script>"""
    return rh.shell("oauth.guide: OAuth setup guides for AI builders", "index.html",
                    hero + lib + script)


# ---------- live generation (SSE) ----------

@app.get("/generate")
def generate():
    app_name = (request.args.get("app") or "").strip()
    if not app_name:
        return Response("missing app", status=400)
    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "?").split(",")[0].strip()
    blocked = _rate_check(ip)
    if blocked:
        def one(msg):
            yield f"data: {json.dumps({'error': msg})}\n\n"
        return Response(one(blocked), mimetype="text/event-stream")
    _rate_commit(ip)

    q: "queue.Queue" = queue.Queue()

    # Capture the agent's log lines and push them to the stream.
    def logline(step, msg):
        q.put({"log": f"{step}: {msg}"})
    orig_log = ag.log

    def worker():
        ag.log = logline
        try:
            g = ag.generate(app_name, do_verify=True)
            q.put({"done": True, "slug": ag.slugify(app_name)})
        except SystemExit as e:
            q.put({"error": str(e)})
        except Exception as e:  # noqa: BLE001
            q.put({"error": repr(e)})
        finally:
            ag.log = orig_log
            q.put(None)

    threading.Thread(target=worker, daemon=True).start()

    def stream():
        while True:
            item = q.get()
            if item is None:
                break
            yield f"data: {json.dumps(item)}\n\n"

    return Response(stream(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# ---------- guide page ----------

@app.get("/guides/<slug>")
def guide(slug):
    if slug in ("demo.html", "demo-full.html"):
        return demo_full() if slug == "demo-full.html" else demo()
    js = GUIDES / f"{slug}.json"
    if not js.exists():
        return redirect("/")
    g = json.loads(js.read_text())
    g["_slug"] = slug
    # Tell the page whether this is a curated library guide, a generated guide
    # already added to the library, or a fresh generation not yet added.
    if slug in LIBRARY_SLUGS:
        g["_state"] = "library"
    elif g.get("_added"):
        g["_state"] = "added"
    else:
        g["_state"] = "generated"
    return rh.guide_page(g, managed_of(g))


@app.get("/add")
def add_to_library():
    """Promote a generated guide into the library grid (this running instance)."""
    slug = (request.args.get("app") or "").strip().lower()
    js = GUIDES / f"{slug}.json"
    if not js.exists() or slug in LIBRARY_SLUGS:
        return Response(json.dumps({"ok": False}), mimetype="application/json")
    g = json.loads(js.read_text())
    g["_added"] = True
    js.write_text(json.dumps(g, indent=2))
    return Response(json.dumps({"ok": True, "slug": slug}), mimetype="application/json")


# ---------- demo animation ----------

@app.get("/demo.html")
def demo():
    from demo_anim import DEMO_HTML
    return Response(DEMO_HTML, mimetype="text/html")


@app.get("/demo-full.html")
def demo_full():
    from demo_anim import DEMO_FULL_HTML
    return Response(DEMO_FULL_HTML, mimetype="text/html")


if __name__ == "__main__":
    if not __import__("os").getenv("OPENAI_API_KEY"):
        print("WARNING: OPENAI_API_KEY not set. Copy .env.example to .env and add your key.")
    print("Open http://localhost:5000")
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), threaded=True)
