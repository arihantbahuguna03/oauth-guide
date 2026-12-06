"""OAuth setup guide agent (OpenAI backend).

Usage:
    python agent/guide_agent.py "Shopify"
    python agent/guide_agent.py "Slack" --no-verify

Pipeline (each step is printed live):
    1. Check Composio managed-auth coverage (local list)
    2. Research official docs with web search -> structured JSON with atomic claims
    3. Verify: a second pass re-checks every claim against its source
    4. Render the guide (Markdown) in the fixed template
    5. Upsert the app's row in the ops table (data/ops_table.csv)

Model: OpenAI Responses API with the built-in web_search tool.
Set OPENAI_API_KEY in .env. Model and search budget are configurable:
    GUIDE_MODEL      (default gpt-4.1)
    GUIDE_MAX_SEARCHES (default 8)  -- advisory; passed to the model in the prompt
"""

import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))
from prompts import RESEARCH_SYSTEM, VERIFY_SYSTEM, research_prompt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GUIDES = ROOT / "guides"
DATA = ROOT / "data"
MODEL = os.getenv("GUIDE_MODEL", "gpt-4.1")
MAX_SEARCHES = int(os.getenv("GUIDE_MAX_SEARCHES", "8"))


def log(step: str, msg: str) -> None:
    print(f"[{dt.datetime.now():%H:%M:%S}] {step:<10} {msg}", flush=True)


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


# ---------- 1. Composio coverage ----------

def composio_managed(app: str) -> str:
    path = DATA / "composio_managed.txt"
    managed = {
        line.strip()
        for line in path.read_text().splitlines()
        if line.strip() and not line.startswith("#")
    }
    return "Yes" if app.lower().strip() in managed else "No"


# ---------- OpenAI helpers ----------

def client():
    from openai import OpenAI

    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY missing. Copy .env.example to .env and add your key.")
    return OpenAI()


SEARCH_TOOL = {"type": "web_search"}


def call(system: str, user: str, use_search: bool = True, on_search=None) -> str:
    """One Responses API call. The model decides when to search; the hosted
    web_search tool runs the searches server-side and the model returns the
    final text. on_search(query) is called for each search the model made,
    for live logging."""
    tools = [SEARCH_TOOL] if use_search else []
    resp = client().responses.create(
        model=MODEL,
        instructions=system,
        input=user,
        tools=tools,
    )
    # Surface the searches the model ran, for live logging.
    for item in getattr(resp, "output", []) or []:
        if getattr(item, "type", "") == "web_search_call":
            action = getattr(item, "action", None)
            query = None
            if action is not None:
                query = getattr(action, "query", None)
                if query is None and isinstance(action, dict):
                    query = action.get("query") or action.get("url")
            if on_search:
                on_search(query or "(search)")
    return resp.output_text


def extract_json(text: str):
    fenced = re.search(r"```(?:json)?\s*(.+?)```", text, re.S)
    if fenced:
        text = fenced.group(1)
    start = min([i for i in (text.find("{"), text.find("[")) if i != -1], default=-1)
    if start == -1:
        raise ValueError("No JSON found in model output")
    end = max(text.rfind("}"), text.rfind("]"))
    return json.loads(text[start:end + 1])


# ---------- 2. Research ----------

def research(app: str, managed: str) -> dict:
    log("research", f"reading official developer docs for {app}")
    text = call(
        RESEARCH_SYSTEM,
        research_prompt(app, managed),
        use_search=True,
        on_search=lambda q: log("search", q),
    )
    guide = extract_json(text)
    log("research", f"{len(guide.get('claims', []))} claims drafted")
    return guide


# ---------- 3. Verify ----------

def verify(guide: dict) -> dict:
    claims = [c for c in guide.get("claims", []) if c.get("source_url")]
    if not claims:
        log("verify", "no sourced claims to check")
        return guide
    log("verify", f"second pass re-checking {len(claims)} sourced claims")
    payload = json.dumps(
        [{"id": c["id"], "text": c["text"], "source_url": c["source_url"]} for c in claims],
        indent=1,
    )
    text = call(VERIFY_SYSTEM, payload, use_search=True,
                on_search=lambda q: log("verify", f"re-checking: {q}"))
    verdicts = {v["id"]: v for v in extract_json(text)}
    for c in guide["claims"]:
        v = verdicts.get(c["id"])
        if not v:
            c["check"] = "unchecked"
            continue
        c["check"] = v["verdict"]
        c["check_note"] = v.get("note", "")
        if v["verdict"] != "supported" and c.get("label") == "sourced":
            c["label"] = "uncertain"  # downgrade anything the checker could not confirm
    counts = {}
    for c in guide["claims"]:
        counts[c.get("check", "unchecked")] = counts.get(c.get("check", "unchecked"), 0) + 1
    log("verify", ", ".join(f"{k}: {n}" for k, n in sorted(counts.items())))
    return guide


# ---------- 4. Render ----------

LABEL = {"sourced": "Sourced", "uncertain": "Uncertain", "verified": "Verified"}


def refs(guide: dict, ids) -> str:
    by_id = {c["id"]: c for c in guide.get("claims", [])}
    out = []
    for i in ids or []:
        c = by_id.get(i)
        if c:
            out.append(f"[{i}, {LABEL.get(c.get('label'), 'Uncertain')}]")
    return " " + " ".join(out) if out else ""


def render(guide: dict, managed: str) -> str:
    today = dt.date.today().isoformat()
    g = guide
    lines = [
        f"# {g['app']} OAuth setup guide",
        f"Last checked: {today} (agent) · Composio managed app: **{managed}**",
        f"Developer portal: {g.get('developer_portal_url', 'not found')}",
        "",
        "## Verdict",
        g.get("verdict", ""),
        "",
        "| Permission level | Example scopes | Tier | Main gate |",
        "|---|---|---|---|",
    ]
    for p in g.get("permission_levels", []):
        lines.append(
            f"| {p['level']} | {', '.join(p.get('example_scopes', []))} | "
            f"{p.get('tier', '?')} | {p.get('main_gate', '')}{refs(g, p.get('claim_ids'))} |"
        )
    t = g.get("time", {})
    lines += [
        "",
        "## Time",
        f"Hands-on work: {t.get('hands_on', 'not stated')} · "
        f"Waiting for approval: {t.get('waiting', 'not stated')}",
        "",
        "## Have ready first",
        *[f"- {x}" for x in g.get("have_ready", [])],
        "",
        "## Steps",
        *[f"{n}. **[{s['who']}]** {s['text']}{refs(g, s.get('claim_ids'))}"
          for n, s in enumerate(g.get("steps", []), 1)],
        "",
        "## Gotchas",
        *[f"- {x}" for x in g.get("gotchas", [])],
        "",
        "## If you're blocked",
        *[f"- {x}" for x in g.get("if_blocked", [])],
        "",
        "## Composio angle",
        ("Composio's managed app is available: start today with it. Switch to your own "
         "OAuth app when you need your brand on the consent screen, custom scopes or "
         "your own rate limits.") if managed == "Yes" else
        ("No Composio managed app: every developer must register their own. "
         "This is a supply gap."),
        "",
        "## Claims and evidence",
        "| ID | Claim | Label | Check | Source |",
        "|---|---|---|---|---|",
    ]
    for c in g.get("claims", []):
        check = c.get("check", "unchecked")
        if c.get("check_note") and check != "supported":
            check += f": {c['check_note']}"
        lines.append(
            f"| {c['id']} | {c['text']} | {LABEL.get(c.get('label'), 'Uncertain')} | "
            f"{check} | {c.get('source_url') or '-'} |"
        )
    return "\n".join(lines) + "\n"


# ---------- 5. Ops table ----------

OPS_FIELDS = ["app", "on_composio_managed", "tier_sign_in", "tier_read", "tier_write",
              "status", "main_blocker", "est_wait", "claims_total", "claims_supported",
              "last_checked"]


def upsert_ops(guide: dict, managed: str) -> None:
    path = DATA / "ops_table.csv"
    rows = []
    if path.exists():
        with path.open() as f:
            rows = [r for r in csv.DictReader(f) if r["app"].lower() != guide["app"].lower()]
    tiers = {p["level"]: p.get("tier", "") for p in guide.get("permission_levels", [])}
    gates = [p for p in guide.get("permission_levels", []) if str(p.get("tier", "")).isdigit()]
    top = max(gates, key=lambda p: int(p["tier"]), default={})
    claims = guide.get("claims", [])
    rows.append({
        "app": guide["app"],
        "on_composio_managed": managed,
        "tier_sign_in": tiers.get("sign_in", ""),
        "tier_read": tiers.get("read", ""),
        "tier_write": tiers.get("write", ""),
        "status": "Live" if managed == "Yes" else "Guide ready",
        "main_blocker": top.get("main_gate", ""),
        "est_wait": guide.get("time", {}).get("waiting", ""),
        "claims_total": len(claims),
        "claims_supported": sum(1 for c in claims if c.get("check") == "supported"),
        "last_checked": dt.date.today().isoformat(),
    })
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=OPS_FIELDS)
        w.writeheader()
        w.writerows(rows)
    log("ops", f"ops_table.csv updated ({len(rows)} apps)")


# ---------- orchestration (reused by the server) ----------

def generate(app: str, do_verify: bool = True) -> dict:
    """Run the full pipeline and write the guide files. Returns the guide dict."""
    managed = composio_managed(app)
    log("composio", f"managed OAuth app available: {managed}")
    guide = research(app, managed)
    if do_verify:
        guide = verify(guide)
    GUIDES.mkdir(exist_ok=True)
    slug = slugify(app)
    (GUIDES / f"{slug}.json").write_text(json.dumps(guide, indent=2))
    (GUIDES / f"{slug}.md").write_text(render(guide, managed))
    log("write", f"guides/{slug}.md and guides/{slug}.json")
    upsert_ops(guide, managed)
    guide["_managed"] = managed
    return guide


# ---------- main ----------

def main() -> None:
    load_dotenv(ROOT / ".env")
    ap = argparse.ArgumentParser(description="Generate an OAuth setup guide for an app.")
    ap.add_argument("app")
    ap.add_argument("--no-verify", action="store_true", help="skip the fact-check pass")
    args = ap.parse_args()
    generate(args.app, do_verify=not args.no_verify)


if __name__ == "__main__":
    main()
