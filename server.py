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
import queue
import sys
import threading
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, Response, request, redirect

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "agent"))

load_dotenv(ROOT / ".env")

import guide_agent as ag          # noqa: E402
import render_html as rh          # noqa: E402

app = Flask(__name__)

GUIDES = ROOT / "guides"
DATA = ROOT / "data"


def load_guides():
    out = []
    for js in sorted(GUIDES.glob("*.json")):
        g = json.loads(js.read_text())
        g["_slug"] = js.stem
        out.append(g)
    return out


def managed_of(g):
    return g.get("_managed") or ag.composio_managed(g["app"])


# ---------- home ----------

@app.get("/")
def home():
    guides = load_guides()
    cards = "".join(rh.guide_card(g, managed_of(g)) for g in guides) or \
        "<p style='color:var(--muted)'>No guides yet — generate one above.</p>"
    hero = """
    <div class=hero><div class=wrap>
      <h1>Know what it takes to get an app's OAuth approved, before you start.</h1>
      <p>Look up any app. Get a guide you can follow and share: how hard it is,
         how long it takes, the exact steps, and where you'll get blocked.</p>
      <form class=search onsubmit="return go(event)">
        <input id=app name=app placeholder="Try Slack, Gmail or Shopify (only these are live right now)" autocomplete=off required>
        <button id=btn type=submit>Generate guide</button>
      </form>
      <div class=hint>Not in the library? The agent researches it live, in about 1 to 2 minutes.</div>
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
    return rh.shell("oauth.guide — OAuth setup guides for AI builders", "index.html",
                    hero + lib + script)


# ---------- live generation (SSE) ----------

@app.get("/generate")
def generate():
    app_name = (request.args.get("app") or "").strip()
    if not app_name:
        return Response("missing app", status=400)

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
    return rh.guide_page(g, managed_of(g))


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
    app.run(port=5000, threaded=True)
