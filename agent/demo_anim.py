"""Auto-playing animated walkthroughs (no recording, no audio, no API).

Two versions, both self-contained HTML:
  - DEMO_HTML       : short ~16s loop for the hero CTA
  - DEMO_FULL_HTML  : longer captioned walkthrough that explains every section
                      (Guides, a guide page + tracker, Evidence, Supply pipeline,
                      the help bot). English subtitles, play/pause, progress bar.

Both mimic the real UI with a fake cursor. Loaded in the demo modal as iframes.
"""

# Shared chrome/styles used by both animations.
_BASE_CSS = r"""
:root{--bg:#0a0c11;--panel:#12151d;--panel2:#161a23;--line:#232935;--line2:#2d3545;
--ink:#eceff4;--muted:#949cad;--muted2:#626b7e;--accent:#6ea8fe;--accent2:#a78bfa;
--green:#34d399;--amber:#fbbf24;}
*{box-sizing:border-box;margin:0;padding:0}
::selection{background:var(--accent);color:#06101f}
html,body{height:100%}
body{background:var(--bg);color:var(--ink);font:14px/1.5 ui-sans-serif,-apple-system,"Segoe UI",Inter,sans-serif;overflow:hidden}
#stage{position:relative;width:100%;height:100%;overflow:hidden}
.scene{position:absolute;inset:0;padding:26px 30px 70px;opacity:0;transition:opacity .4s;overflow:hidden}
.scene.on{opacity:1}
#cur{position:absolute;width:20px;height:20px;z-index:50;left:50%;top:60%;
transition:left .9s cubic-bezier(.4,0,.2,1),top .9s cubic-bezier(.4,0,.2,1);pointer-events:none}
#cur svg{filter:drop-shadow(0 2px 3px rgba(0,0,0,.5))}
#cur.click:after{content:"";position:absolute;left:-6px;top:-6px;width:30px;height:30px;border-radius:99px;
border:2px solid var(--accent);animation:ping .5s ease-out}
@keyframes ping{from{transform:scale(.3);opacity:.9}to{transform:scale(1.3);opacity:0}}
.logo{font-weight:700;font-size:15px;margin-bottom:20px}.logo span{color:var(--accent)}
h1{font-size:23px;letter-spacing:-.02em;margin-bottom:14px;max-width:520px;line-height:1.2}
.nav{position:absolute;top:26px;right:30px;font-size:12px;color:var(--muted2)}
.nav b{color:var(--ink)}.nav span{margin-left:16px}
.srch{display:flex;gap:8px;max-width:440px}
.srch .box{flex:1;background:var(--panel);border:1px solid var(--line2);border-radius:9px;padding:11px 13px;color:var(--muted2)}
.srch .box b{color:var(--ink);font-weight:400}
.srch .go{background:var(--accent);color:#06101f;border-radius:9px;padding:11px 16px;font-weight:600}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:11px;margin-top:20px}
.c{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px;transition:border-color .25s,transform .25s}
.c.hot{border-color:var(--accent);transform:translateY(-3px)}
.c .t{display:flex;justify-content:space-between;align-items:center;margin-bottom:7px}
.c h3{font-size:15px}.c .tag{font-size:9.5px;font-weight:600;padding:2px 7px;border-radius:99px}
.tag.live{background:rgba(52,211,153,.14);color:#6ee7b7}.tag.gap{background:rgba(251,191,36,.14);color:#fcd34d}
.c p{font-size:11px;color:var(--muted);line-height:1.45;margin-bottom:10px;min-height:46px}
.lv{display:flex;gap:7px;border-top:1px solid var(--line);padding-top:9px}
.lv .b{font-size:9px;color:var(--muted2)}
.pin{display:inline-flex;align-items:center;justify-content:center;width:16px;height:16px;border-radius:5px;font-size:9px;font-weight:700;color:#06101f;margin-top:3px}
.gtitle{font-size:21px;letter-spacing:-.02em;margin-bottom:4px}
.gmeta{font-size:11px;color:var(--muted2);margin-bottom:14px}
.verdict{background:var(--panel2);border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:10px;padding:11px 13px;font-size:12.5px;margin-bottom:16px}
.phead{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px}
.phead .lbl{font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted2);font-weight:600}
.phead .cnt{font-size:12.5px;font-weight:600}
.bar{height:6px;background:var(--panel);border:1px solid var(--line);border-radius:99px;overflow:hidden;margin-bottom:14px}
.fill{height:100%;width:0;background:linear-gradient(90deg,var(--accent),var(--accent2));transition:width .5s}
.step{display:flex;gap:10px;align-items:flex-start;padding:8px 0;border-bottom:1px solid var(--line);font-size:12px}
.ck{flex-shrink:0;width:21px;height:21px;border:1.5px solid var(--line2);border-radius:7px;background:var(--panel);display:flex;align-items:center;justify-content:center;transition:all .25s}
.step.done .ck{background:var(--accent);border-color:var(--accent)}
.step.done .ck:after{content:"\2713";color:#06101f;font-size:12px;font-weight:800}
.step.done .tx{opacity:.5;text-decoration:line-through}
.who{font-size:9px;font-weight:700;padding:1px 6px;border-radius:4px;margin-right:7px}
.who.ag{background:rgba(167,139,250,.16);color:#c4b5fd}.who.yo{background:rgba(110,168,254,.16);color:#93c5fd}
.ev{width:100%;border-collapse:collapse;font-size:11px;margin-top:8px}
.ev th,.ev td{border:1px solid var(--line);padding:6px 8px;text-align:left}
.ev th{background:var(--panel2);color:var(--muted)}
.pill{font-size:9.5px;font-weight:600;padding:1px 6px;border-radius:5px}
.pill.S{background:rgba(110,168,254,.14);color:#93c5fd}.pill.U{background:rgba(251,191,36,.14);color:#fcd34d}
.ok{color:var(--green)}.no{color:var(--amber)}
.eyebrow{font-size:10.5px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted2);font-weight:600;margin-bottom:12px}
.mt{display:grid;grid-template-columns:repeat(4,1fr);gap:9px;margin:4px 0 16px}
.mt .m{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px}
.mt .m b{display:block;font-size:20px;letter-spacing:-.02em}.mt .m span{color:var(--muted);font-size:10.5px}
.pt{width:100%;border-collapse:collapse;font-size:10.5px}
.pt th,.pt td{border:1px solid var(--line);padding:5px 7px;text-align:left}
.pt th{background:var(--panel2);color:var(--muted)}
/* help-bot mock */
.hbbtn{position:absolute;right:28px;bottom:76px;width:42px;height:42px;border-radius:99px;background:var(--accent);color:#06101f;font-size:20px;font-weight:700;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 20px rgba(0,0,0,.4)}
.hbpanel{position:absolute;right:28px;bottom:128px;width:300px;background:var(--panel);border:1px solid var(--line2);border-radius:14px;overflow:hidden;opacity:0;transform:translateY(8px);transition:all .3s}
.hbpanel.show{opacity:1;transform:none}
.hbh{padding:11px 14px;border-bottom:1px solid var(--line);font-weight:600;font-size:13px}
.hblog{padding:12px 14px;display:flex;flex-direction:column;gap:8px;font-size:12px}
.hb-b{background:var(--panel2);border:1px solid var(--line);border-radius:9px;padding:8px 10px;align-self:flex-start;max-width:90%}
.hb-u{background:var(--accent);color:#06101f;border-radius:9px;padding:8px 10px;align-self:flex-end;max-width:90%;font-weight:500}
"""

_CAPTION_CSS = r"""
#cc{position:absolute;left:0;right:0;bottom:46px;text-align:center;padding:0 40px;z-index:40}
#cc span{background:rgba(6,8,12,.9);color:#fff;font-size:14px;line-height:1.5;padding:7px 14px;border-radius:8px;
display:inline-block;max-width:80%;box-shadow:0 2px 10px rgba(0,0,0,.4)}
#bar-wrap{position:absolute;left:0;right:0;bottom:0;height:40px;display:flex;align-items:center;gap:12px;
padding:0 18px;background:rgba(6,8,12,.92);border-top:1px solid var(--line)}
#pp{cursor:pointer;color:var(--ink);font-size:14px;width:20px;text-align:center;user-select:none}
#tl{flex:1;height:6px;background:var(--line);border-radius:99px;overflow:hidden;cursor:pointer;
  box-shadow:0 0 0 6px transparent;background-clip:padding-box}
#tlf{height:100%;width:0;background:var(--accent);border-radius:99px;pointer-events:none}
#tt{font-size:11px;color:var(--muted2);font-variant-numeric:tabular-nums;min-width:70px;text-align:right}
#spd{display:flex;gap:3px}
#spd button{background:transparent;border:1px solid var(--line);color:var(--muted2);font:inherit;font-size:10.5px;padding:2px 6px;border-radius:5px;cursor:pointer;font-variant-numeric:tabular-nums;line-height:1.3}
#spd button.on{background:var(--accent);border-color:var(--accent);color:#06101f;font-weight:700}
"""

_CURSOR_SVG = ('<svg width=20 height=20 viewBox="0 0 20 20"><path d="M2 2l6 14 2.5-5.5L16 8z" '
               'fill="#fff" stroke="#06101f" stroke-width="1"/></svg>')

# UI fragments reused across scenes
_CARDS = """
    <div class=cards>
      <div class="c" id=cGmail><div class=t><h3>Gmail</h3><span class="tag live">Composio managed</span></div>
        <p>Sign-in is instant, but reading mail needs restricted-scope verification and a yearly audit.</p>
        <div class=lv><div class=b>SIGN-IN<br><span class=pin style="background:var(--green)">1</span></div>
        <div class=b>READ<br><span class=pin style="background:#fb923c">4</span></div>
        <div class=b>WRITE<br><span class=pin style="background:#fb923c">4</span></div></div></div>
      <div class="c" id=cShop><div class=t><h3>Shopify</h3><span class="tag gap">Supply gap</span></div>
        <p>Free to build on a dev store; real orders and customer data need App Store review.</p>
        <div class=lv><div class=b>SIGN-IN<br><span class=pin style="background:var(--green)">1</span></div>
        <div class=b>READ<br><span class=pin style="background:var(--green)">1</span></div>
        <div class=b>WRITE<br><span class=pin style="background:var(--green)">1</span></div></div></div>
      <div class=c><div class=t><h3>Slack</h3><span class="tag live">Composio managed</span></div>
        <p>Build in your workspace in minutes; going public needs Slack's review.</p>
        <div class=lv><div class=b>SIGN-IN<br><span class=pin style="background:var(--green)">1</span></div>
        <div class=b>READ<br><span class=pin style="background:#a3e635">2</span></div>
        <div class=b>WRITE<br><span class=pin style="background:#a3e635">2</span></div></div></div>
    </div>"""

_GUIDE_BODY = """
    <div class=gtitle>Gmail</div>
    <div class=gmeta>Portal: console.cloud.google.com &middot; Composio managed: Yes</div>
    <div class=verdict>Sign-in is instant, but read and write use restricted scopes that need Google verification plus a yearly security assessment.</div>
    <div class=phead><span class=lbl>Your progress</span><span class=cnt id=cnt>0 of 4 done</span></div>
    <div class=bar><div class=fill id=fill></div></div>
    <div class="step" id=st0><div class=ck></div><div class=tx><span class="who yo">You</span>Create a Google Cloud project and open the OAuth consent screen</div></div>
    <div class="step" id=st1><div class=ck></div><div class=tx><span class="who ag">Agent</span>Classify each scope as basic, sensitive or restricted</div></div>
    <div class="step" id=st2><div class=ck></div><div class=tx><span class="who yo">You</span>Test with up to 100 users before verification</div></div>
    <div class="step" id=st3><div class=ck></div><div class=tx><span class="who yo">You</span>Submit for verification; restricted scopes add a security audit</div></div>"""


# ----------------------------------------------------------------------------
# SHORT loop (hero CTA)
# ----------------------------------------------------------------------------
DEMO_HTML = ("<!doctype html><html lang=en><head><meta charset=utf-8><style>" + _BASE_CSS + r"""
.cap{position:absolute;left:30px;bottom:22px;right:30px;font-size:13px;color:var(--muted);background:rgba(10,12,17,.7);padding:8px 0}
.cap b{color:var(--ink);font-weight:600}
</style></head><body><div id=stage>
  <div id=cur>""" + _CURSOR_SVG + r"""</div>
  <div class="scene" id=s1>
    <div class=logo>oauth<span>.guide</span></div>
    <h1>Know what it takes to get an app's OAuth approved, before you start.</h1>
    <div class=srch><div class="box" id=sbox><b>&nbsp;</b></div><div class=go>Generate guide</div></div>
    """ + _CARDS + r"""
    <div class=cap><b>Look up any app.</b> Each guide rates sign-in, read and write separately.</div>
  </div>
  <div class="scene" id=s2>""" + _GUIDE_BODY + r"""
    <div class=cap><b>Follow the steps and tick them off.</b> Agent does the research; you do the logins.</div>
  </div>
  <div class="scene" id=s3>
    <div class=gtitle>Gmail &middot; evidence</div>
    <div class=gmeta>Every claim is sourced, then fact-checked by a second agent pass.</div>
    <table class=ev><tr><th>Claim</th><th>Label</th><th>Fact-check</th></tr>
      <tr><td>OpenID sign-in is self-serve</td><td><span class="pill S">Sourced</span></td><td class=ok>supported</td></tr>
      <tr><td>gmail.readonly is a restricted scope</td><td><span class="pill S">Sourced</span></td><td class=ok>supported</td></tr>
      <tr><td>Unverified apps capped at 100 users for the project lifetime</td><td><span class="pill S">Sourced</span></td><td class=ok>supported</td></tr>
      <tr><td>gmail.send verification takes 3 days</td><td><span class="pill U">Uncertain</span></td><td class=no>downgraded</td></tr>
    </table>
    <div class=cap><b>Judgment about evidence.</b> Anything the checker can't confirm is flagged, not hidden.</div>
  </div>
</div>
<script>
var cur=document.getElementById('cur');
function moveTo(sel,ox){var el=document.querySelector(sel);if(!el)return;var r=el.getBoundingClientRect();
  cur.style.left=(r.left+(ox!=null?ox:r.width/2))+'px';cur.style.top=(r.top+r.height/2)+'px';}
function click(){cur.classList.remove('click');void cur.offsetWidth;cur.classList.add('click');}
function show(id){['s1','s2','s3'].forEach(function(s){document.getElementById(s).classList.toggle('on',s===id);});}
function type(t){var b=document.querySelector('#sbox b');b.textContent='';var i=0;
  (function x(){if(i<=t.length){b.textContent=t.slice(0,i)||' ';i++;setTimeout(x,70);}})();}
var T=[];function at(ms,fn){T.push(setTimeout(fn,ms));}
function run(){T.forEach(clearTimeout);T=[];show('s1');document.querySelector('#sbox b').innerHTML='&nbsp;';
  ['st0','st1','st2','st3'].forEach(function(s){document.getElementById(s).classList.remove('done');});
  document.getElementById('fill').style.width='0';document.getElementById('cnt').textContent='0 of 4 done';
  document.getElementById('cGmail').classList.remove('hot');cur.style.left='55%';cur.style.top='70%';
  at(600,function(){moveTo('#sbox',30);});at(1500,function(){click();type('Gmail');});
  at(3200,function(){moveTo('.go');});at(3900,click);
  at(4400,function(){moveTo('#cGmail');document.getElementById('cGmail').classList.add('hot');});
  at(5300,click);at(5900,function(){show('s2');cur.style.left='-40px';});
  ['st0','st1','st2','st3'].forEach(function(id,k){
    at(6800+k*900,function(){moveTo('#'+id+' .ck');});
    at(7150+k*900,function(){click();document.getElementById(id).classList.add('done');
      document.getElementById('cnt').textContent=(k+1)+' of 4 done';
      document.getElementById('fill').style.width=(25*(k+1))+'%';});});
  at(11400,function(){show('s3');cur.style.left='-40px';});at(15200,run);}
window.onload=run;
</script></body></html>""")


# ----------------------------------------------------------------------------
# FULL captioned walkthrough (play/pause, subtitles, progress)
# ----------------------------------------------------------------------------
DEMO_FULL_HTML = ("<!doctype html><html lang=en><head><meta charset=utf-8><style>"
                  + _BASE_CSS + _CAPTION_CSS + r"""</style></head><body><div id=stage>
  <div id=cur>""" + _CURSOR_SVG + r"""</div>

  <div class="scene" id=f1>
    <div class=logo>oauth<span>.guide</span></div>
    <h1>Know what it takes to get an app's OAuth approved, before you start.</h1>
    <div class=srch><div class="box" id=sbox><b>&nbsp;</b></div><div class=go>Generate guide</div></div>
  </div>

  <div class="scene" id=f2>
    <div class=nav><b>Guides</b><span>Supply pipeline</span><span>Evidence</span></div>
    <div class=eyebrow>Guide library</div>""" + _CARDS + r"""
  </div>

  <div class="scene" id=f3>""" + _GUIDE_BODY + r"""</div>

  <div class="scene" id=f4>
    <div class=nav>Guides<span>Supply pipeline</span><span><b>Evidence</b></span></div>
    <div class=gtitle>Evidence</div>
    <div class=gmeta>Every claim is sourced, then fact-checked by a second agent pass.</div>
    <table class=ev><tr><th>Claim</th><th>Label</th><th>Fact-check</th></tr>
      <tr><td>OpenID sign-in is self-serve</td><td><span class="pill S">Sourced</span></td><td class=ok>supported</td></tr>
      <tr><td>gmail.readonly is a restricted scope</td><td><span class="pill S">Sourced</span></td><td class=ok>supported</td></tr>
      <tr><td>Unverified apps capped at 100 users for the project lifetime</td><td><span class="pill S">Sourced</span></td><td class=ok>supported</td></tr>
      <tr><td>gmail.send verification takes 3 days</td><td><span class="pill U">Uncertain</span></td><td class=no>downgraded</td></tr>
    </table>
  </div>

  <div class="scene" id=f5>
    <div class=nav>Guides<span><b>Supply pipeline</b></span><span>Evidence</span></div>
    <div class=eyebrow>Supply pipeline</div>
    <div class=mt>
      <div class=m><b>3</b><span>Apps tracked</span></div>
      <div class=m><b>2</b><span>Live (managed)</span></div>
      <div class=m><b>1</b><span>Supply gap</span></div>
      <div class=m><b>85%</b><span>Claims verified</span></div>
    </div>
    <table class=pt><tr><th>App</th><th>Managed</th><th>Read</th><th>Status</th><th>Main blocker</th></tr>
      <tr><td>Gmail</td><td>Yes</td><td>4</td><td>Live</td><td>Restricted-scope verification + annual audit</td></tr>
      <tr><td>Shopify</td><td>No</td><td>1</td><td>Guide ready</td><td>App Store review for real orders</td></tr>
      <tr><td>Slack</td><td>Yes</td><td>2</td><td>Live</td><td>Marketplace review to publish</td></tr>
    </table>
  </div>

  <div class="scene" id=f6>
    <div class=logo>oauth<span>.guide</span></div>
    <h1 style="font-size:20px;max-width:440px">Stuck on a term? The assistant explains how everything works.</h1>
    <div class="hbpanel" id=hbp>
      <div class=hbh>Need a hand?</div>
      <div class=hblog>
        <div class=hb-u>What does Composio managed mean?</div>
        <div class=hb-b>It means Composio already runs an approved OAuth app, so you can connect today without registering anything. A supply gap means no managed app exists yet.</div>
      </div>
    </div>
    <div class=hbbtn>?</div>
  </div>

  <div id=cc><span id=cctxt></span></div>
  <div id=bar-wrap><div id=pp>&#10073;&#10073;</div><div id=tl><div id=tlf></div></div><div id=spd></div><div id=tt>0:00 / 0:00</div></div>
</div>
<script>
var cur=document.getElementById('cur');
function moveTo(sel,ox){var el=document.querySelector(sel);if(!el)return;var r=el.getBoundingClientRect();
  cur.style.left=(r.left+(ox!=null?ox:r.width/2))+'px';cur.style.top=(r.top+r.height/2)+'px';}
function click(){cur.classList.remove('click');void cur.offsetWidth;cur.classList.add('click');}
function show(id){['f1','f2','f3','f4','f5','f6'].forEach(function(s){document.getElementById(s).classList.toggle('on',s===id);});}
function type(t){var b=document.querySelector('#sbox b');b.textContent='';var i=0;
  (function x(){if(i<=t.length){b.textContent=t.slice(0,i)||' ';i++;setTimeout(x,65);}})();}
function cap(t){document.getElementById('cctxt').textContent=t;}
function resetGuide(){['st0','st1','st2','st3'].forEach(function(s){var e=document.getElementById(s);if(e)e.classList.remove('done');});
  var f=document.getElementById('fill');if(f)f.style.width='0';var c=document.getElementById('cnt');if(c)c.textContent='0 of 4 done';}

// timeline: array of {t: ms from start, fn}
var SCRIPT=[
 {t:0,    f:function(){show('f1');document.querySelector('#sbox b').innerHTML='&nbsp;';cur.style.left='55%';cur.style.top='70%';
    cap("Before an AI agent can use an app like Gmail, someone must set up OAuth and often get it approved.");}},
 {t:1600, f:function(){moveTo('#sbox',30);}},
 {t:2400, f:function(){click();type('Gmail');cap("You start by looking up the app you need.");}},
 {t:4200, f:function(){moveTo('.go');}},
 {t:4900, f:function(){click();}},
 {t:5600, f:function(){show('f2');cur.style.left='-40px';
    cap("The Guides page is a library. Each app is rated 1 to 5 for sign-in, read and write, separately.");}},
 {t:8200, f:function(){moveTo('#cGmail');document.getElementById('cGmail').classList.add('hot');}},
 {t:9000, f:function(){click();}},
 {t:9600, f:function(){show('f3');resetGuide();cur.style.left='-40px';
    cap("Open a guide and you get the verdict, the time to expect, and the exact steps.");}},
 {t:12200,f:function(){cap("Each step is tagged. Agent is what the tool can do for you. You is what needs your own login.");}},
 {t:15000,f:function(){cap("Check steps off as you go. Your progress saves in your browser.");}},
 {t:15600,f:function(){moveTo('#st0 .ck');}},
 {t:16000,f:function(){click();document.getElementById('st0').classList.add('done');document.getElementById('cnt').textContent='1 of 4 done';document.getElementById('fill').style.width='25%';}},
 {t:16700,f:function(){moveTo('#st1 .ck');}},
 {t:17100,f:function(){click();document.getElementById('st1').classList.add('done');document.getElementById('cnt').textContent='2 of 4 done';document.getElementById('fill').style.width='50%';}},
 {t:18200,f:function(){show('f4');cur.style.left='-40px';
    cap("The Evidence page shows every claim, where it came from, and whether a second agent pass could confirm it.");}},
 {t:21500,f:function(){cap("Anything the fact-checker can't confirm is marked Uncertain, never hidden.");}},
 {t:23500,f:function(){show('f5');cap("The Supply pipeline is the operator's view: how many apps are live, which are gaps, and how healthy the evidence is.");}},
 {t:27000,f:function(){cap("It's measured on supply and the health of supply, not usage.");}},
 {t:29000,f:function(){show('f6');document.getElementById('hbp').classList.remove('show');
    cap("And if a term is new, the built-in assistant explains how any part of the site works.");}},
 {t:30200,f:function(){moveTo('.hbbtn');}},
 {t:30800,f:function(){click();document.getElementById('hbp').classList.add('show');}},
 {t:33500,f:function(){cap("Guides you can follow, share, and trust. That's oauth.guide.");}},
 {t:36500,f:function(){/* end */}}
];
var END=36500;
var playing=true,start=performance.now(),raf,elapsed=0,speed=1;
function fmt(ms){ms=Math.max(0,ms);var s=Math.floor(ms/1000);return Math.floor(s/60)+':'+('0'+(s%60)).slice(-2);}
// Apply the state the demo should be in at time `ms` by replaying every step
// whose t <= ms, in order (steps are idempotent: they set absolute state).
function applyAt(ms){for(var i=0;i<SCRIPT.length;i++){if(SCRIPT[i].t<=ms)SCRIPT[i].f();}}
function seekTo(ms){ms=Math.max(0,Math.min(END,ms));elapsed=ms;start=performance.now()-ms/speed;applyAt(ms);paintBar();}
function paintBar(){document.getElementById('tlf').style.width=Math.min(100,100*elapsed/END)+'%';
  document.getElementById('tt').textContent=fmt(elapsed)+' / '+fmt(END);}
var _lastApplied=-1;
function tick(now){
  elapsed=(now-start)*speed;
  // fire any steps crossed since last frame
  for(var i=0;i<SCRIPT.length;i++){if(SCRIPT[i].t>_lastApplied&&SCRIPT[i].t<=elapsed)SCRIPT[i].f();}
  _lastApplied=elapsed;
  paintBar();
  if(elapsed>=END){start=performance.now();elapsed=0;_lastApplied=-1;applyAt(0);}
  if(playing)raf=requestAnimationFrame(tick);
}
document.getElementById('pp').onclick=function(){
  playing=!playing;this.innerHTML=playing?'&#10073;&#10073;':'&#9654;';
  if(playing){start=performance.now()-elapsed/speed;_lastApplied=elapsed;raf=requestAnimationFrame(tick);}
  else{cancelAnimationFrame(raf);}
};
// click/scrub the timeline to seek
var tl=document.getElementById('tl');
function seekFromEvent(e){var r=tl.getBoundingClientRect();var x=(e.clientX!=null?e.clientX:e.touches[0].clientX)-r.left;
  seekTo(END*Math.max(0,Math.min(1,x/r.width)));_lastApplied=elapsed;}
tl.style.cursor='pointer';
tl.addEventListener('click',seekFromEvent);
var dragging=false;
tl.addEventListener('mousedown',function(e){dragging=true;seekFromEvent(e);});
window.addEventListener('mousemove',function(e){if(dragging)seekFromEvent(e);});
window.addEventListener('mouseup',function(){dragging=false;});
(function(){var rates=[0.25,0.5,1,1.5,2];var box=document.getElementById('spd');
  rates.forEach(function(r){var b=document.createElement('button');b.textContent=r+'x';if(r===1)b.className='on';
    b.onclick=function(){
      // preserve current elapsed across the speed change
      var e=elapsed;speed=r;start=performance.now()-e/speed;
      var bs=box.querySelectorAll('button');for(var i=0;i<bs.length;i++)bs[i].className='';b.className='on';};
    box.appendChild(b);});})();
window.onload=function(){applyAt(0);_lastApplied=-1;raf=requestAnimationFrame(tick);};
</script></body></html>""")


def write_demo(site_dir):
    (site_dir / "demo.html").write_text(DEMO_HTML)
    (site_dir / "demo-full.html").write_text(DEMO_FULL_HTML)
