# oauth.guide

**Know what it takes to get an app's OAuth approved, before you start, and the same engine run as Composio's supply pipeline.**

- **Live site:** https://arihantbahuguna03.github.io/oauth-guide/
- **Live generation (backend):** https://oauth-guide-zwrm.onrender.com  *(free tier; first request after ~15 min idle takes ~30-60s to wake)*
- **Repo:** https://github.com/arihantbahuguna03/oauth-guide
- **Walkthrough:** built into the site. "Watch demo" on the homepage (Quick tour + a full captioned walkthrough of Guides / Supply pipeline / Evidence)

---

## The idea in one paragraph

Before an agent can act in Gmail, Slack or Shopify, someone has to register an OAuth app with that provider and get it approved. For a developer that's a confusing, undocumented wait, you don't find out something needs a security audit until you're three steps in. For Composio it's the supply problem: every toolkit with a managed login is an OAuth app Composio registered, got approved, and keeps healthy. As pulled from Composio's docs on 5 Dec 2026, the catalog had 1,069 toolkits; of the 687 that use OAuth, 139 ship a Composio-managed app and 548 still make every developer bring their own. So this project is two things built from one engine: a guide a developer can follow, and a pipeline view that shows which apps are live, which are blocked, and why.

## What's actually shipped

| Part | What it does |
|---|---|
| **Guide library** | Five ready-to-use guides: four hand-reviewed from the start (GitHub, Gmail, Slack, Shopify) plus Zoom, which the agent generated live and was then fact-checked against Zoom's own docs and added to the library. Each guide has a managed-vs-bring-your-own decision up top, a per-permission difficulty rating, exact steps, and where you'll get blocked. Apps generated on demand that have not been added stay separate and are labelled as freshly generated, not yet curated |
| **Live generation** | Type any app the library doesn't have. A hosted agent researches the provider's official docs in real time, rates the tiers, drafts the guide, and runs a second fact-check pass, and you watch the steps stream, then land on the finished guide (demonstrated live for Notion and Linear) |
| **Evidence page** | Every atomic claim across all guides, each labelled Sourced or Uncertain, then fact-checked supported / contradicted / unsupported against its cited source, with the source link |
| **Supply pipeline** | The library viewed as Composio's supply function: what's live, what's a gap, and the health of the evidence. Every number is computed from the real guide records |
| `agent/guide_agent.py` | The engine: app name in → research → tier → sourced guide → fact-check → ops-table row |
| `server.py` | Flask backend that streams the live generation over SSE, rate-capped per IP and per day |
| `build_site.py` | Builds the static site (`site/`, mirrored to `docs/` for GitHub Pages) |

## The difficulty scale

The agent doesn't pick "easy" or "hard" by feel. Tier = the highest gate hit for the scopes you need to let outside users connect in production, rated separately for sign-in, read and write.

| Tier | Meaning |
|---|---|
| 1 Instant | Self-serve, no review |
| 2 Works now, review to go public | Works today with limits (warning screen, user cap, lower rate limits) until reviewed |
| 3 Review required | Provider must approve before outside users connect |
| 4 Review + security audit | Tier 3 plus a third-party security assessment, often yearly |
| 5 Gated | Partner programme, paid API plan or sales contact first |

Why per permission level: Gmail sign-in is Tier 1, but reading mail is Tier 4. One label per app hides the thing a developer most needs to know.

## Evidence and accuracy

The agent runs a second pass that re-checks every claim against its cited source and marks it supported, contradicted, or unsupported. Anything not supported is labelled **Uncertain** and is never allowed to appear as a confident instruction or a guaranteed timeline.

The current counts (claims checked, supported, contradicted, unsupported, and the pass rate) are computed at build time from the guide records and shown live on the [Evidence page](https://arihantbahuguna03.github.io/oauth-guide/accuracy.html). They are deliberately not duplicated here, so there is one source of truth and the number a reviewer sees is always the real one.

The contradicted and unsupported claims are shown on the Evidence page, not hidden. The point of the fact-check layer is that a wrong source gets flagged rather than published as fact: a claim whose cited source does not actually support it is marked Uncertain and never rendered as a confident instruction or a guaranteed timeline.

## Honest limits

This is where the submission is deliberately straight with you:

- **Nothing has been verified by a real hands-on setup yet.** All timings and gates come from each provider's official docs, read and fact-checked by the agent, not from me personally registering and submitting each app. The site says this plainly (0 hand-verified) and the pipeline's next stage is exactly that: run each setup by hand and upgrade confirmed claims from Sourced to Verified.
- **Approval times come from docs, not experience** so they're ranges, labelled "from docs" or "not documented," and never a promised number.
- **The agent can be wrong.** That's why every claim carries a label and the Evidence page exists.
- **Live generation runs on a free tier**, so the first request after idle is slow, and it's rate-capped (30s per IP, 40/day) to keep cost near zero.
- **A handful of apps done with a visible evidence trail, not forty done shallowly.** The library is a demonstration; live generation is how it reaches 100+.

## Supply pipeline (how I'd run this at Composio)

The pipeline tab treats every guide as a row: Researched → Guide ready → OAuth app created → In review → Approved → Live. The first two stages the agent fills on demand; the rest need a human login or a provider action.

Metrics worth owning:
- **Supply:** apps live with managed auth, apps added per week, open supply gaps
- **Health of supply:** % of live toolkits re-verified recently, first-pass QA rate, rework rate
- **Pipeline:** apps blocked and why, median tier, median days in review

Cheapest supply wins to look at first: Composio already runs verified Google OAuth apps for Gmail, Drive, Docs, Sheets, Slides and Calendar, but Google Forms, Chat and Contacts have no managed app. Adding scopes to an already-verified Google project is likely far cheaper than onboarding a new provider: no new privacy policy, no new review queue, no new security assessment. (Hypothesis from the managed-vs-gap data, not yet verified by setup.)

## With two more weeks

- A scheduled freshness checker that re-reads each provider's docs, flags changes, and marks the affected guide stale
- The next 10 gap apps, ranked by developer demand against tier cost
- A review-submission drafter: generate the scope justifications and demo-video script straight from the guide
- Run live generation on 20 random apps and publish the measured failure rate

## Time spent

~7 hours, roughly 2h on the agent/engine, 1.5h on the guides and fact-checking, 1.5h on the site and design, 1h on live-generation deploy (GitHub Pages + Render), 1h on the demo, evidence and supply-pipeline views.

---

## Run it locally

```
pip install -r requirements.txt
cp .env.example .env              # add your own OpenAI API key
python agent/guide_agent.py "Shopify"   # generate a guide for any app
python build_site.py                    # writes site/ (and copy to docs/ for Pages)
python server.py                        # runs the live-generation backend on :5000
```

The engine uses the OpenAI Responses API with the built-in `web_search` tool (model `gpt-4.1` by default). No credentials are in this repo, and `.env` is git-ignored.
