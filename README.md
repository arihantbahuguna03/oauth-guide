# OAuth Supply

**Setup guides for third-party OAuth apps, and the same engine run as Composio's supply pipeline.**

Live site: [FILL: link] · 3-minute walkthrough: [FILL: Loom link]

---

## The idea in one paragraph

Before an agent can act in Gmail, Slack or Shopify, someone has to register an OAuth app with that provider and get it approved. For developers that's a confusing, undocumented wait. For Composio it's the supply problem: every toolkit with a managed login is an OAuth app Composio registered, got approved, and keeps healthy. Composio's catalog has 1,069 toolkits; of the 687 that use OAuth, 139 have a Composio-managed app and 548 still make every developer bring their own (Composio docs, 5 Dec 2026). So this project is two things built from one engine: a guide a developer can follow, and a pipeline view that shows which apps are live, which are blocked, and why.

## What's in here

| Part | What it does |
|---|---|
| `agent/guide_agent.py` | App name in → researches official docs → rates difficulty per permission level → writes a guide where every claim is sourced or marked Uncertain → a second pass fact-checks each claim → updates the ops table |
| `setup-logs/` | My hands-on attempts on Slack, Gmail and Shopify: every screen, requirement, blocker and timing |
| `agent/scorecard.py` | Compares the agent's claims with what I saw by hand |
| `build_site.py` | Static site: guide library, supply pipeline, accuracy |

## The difficulty scale

The agent doesn't pick "easy" or "hard" by feel. Tier = the highest gate hit for the scopes you need, to let outside users connect in production, rated separately for sign-in, read and write.

| Tier | Meaning |
|---|---|
| 1 Instant | Self-serve, no review |
| 2 Works now, review to go public | Works today with limits (warning screen, user cap, lower rate limits) until reviewed |
| 3 Review required | Provider must approve before outside users connect |
| 4 Review + security audit | Tier 3 plus a third-party security assessment, often yearly |
| 5 Gated | Partner programme, paid API plan or sales contact first |

Why per permission level: Gmail sign-in is Tier 1, but reading mail is Tier 4. One label per app hides the thing a developer most needs to know.

## Evidence

**Hands-on setups** (personal accounts, stopped before any paid step or real review submission):

| App | Composio managed? | Hands-on time | Where I stopped | Biggest surprise |
|---|---|---|---|---|
| Slack | Yes | [FILL] | [FILL] | [FILL] |
| Gmail (Google Cloud) | Yes | [FILL] | [FILL] | [FILL] |
| Shopify | **No (supply gap)** | [FILL] | [FILL] | [FILL] |

**Accuracy scorecard** (agent run blind, before my setups):

[FILL: paste data/scorecard.md table]

The agent made [N] claims: [N] confirmed by hand, [N] wrong, [N] couldn't be checked. Of the wrong ones, the fact-check pass had already flagged [N].

## Things the docs don't tell you

- **Approval changes features, not just access.** Composio runs two Slack apps: the Slack-approved one has higher rate limits but doesn't receive four message triggers; the unapproved one gets every trigger at lower limits. Since May 2025, unapproved commercially distributed Slack apps are limited to 1 request/minute on message history. [FILL: what I saw in the Slack console]
- **Google's 100-user cap never resets.** It counts over the project's whole lifetime, so testing on a project you later ship burns the cap. [FILL: confirm from setup]
- **Shopify sequencing trap:** you can't apply for protected customer data while the app is under review, so ask for it first. [FILL: confirm from setup]
- [FILL: anything else from the logs]

## Supply pipeline (how I'd run this at Composio)

The ops tab treats every guide as a row in a pipeline: Researched → Guide ready → OAuth app created → In review → Approved → Live.

Metrics I'd own:
- **Supply:** apps live with managed auth, and apps added per week
- **Health of supply:** % of live toolkits re-verified in the last 30 days, open breakages, rate-limit incidents
- **Pipeline:** apps blocked and why, median days in review, by tier

Cheapest supply wins I'd look at first: Google Forms, Chat and Contacts have no managed app, but Composio already runs verified Google apps for Gmail, Drive and Sheets. Adding scopes to an existing verified project is likely far cheaper than a new provider. [Hypothesis, not verified.]

## What repeated, and what I'd automate

Across all three setups the same steps came up: [FILL: e.g. privacy policy URL, redirect URI, per-scope justification, demo video, finding which scopes trigger review].

- **Automated now:** researching the provider's process, rating the tier, drafting the guide, fact-checking claims, updating the pipeline row
- **Still manual (and why):** creating the app needs a human login; review submissions need a human owner
- **Next to automate:** a scheduled re-check of each provider's docs that flags changes and marks the guide stale; drafting review submissions (scope justifications, demo script) from the guide

## Honest limits

- 3 apps done properly, not 30 done shallowly
- No review was actually submitted, so approval times come from docs, not experience
- The agent can be wrong; that's why every claim carries a label and the scorecard exists
- [FILL: anything that broke]

## With two more weeks

[FILL: e.g. freshness checker on a schedule, 10 more gap apps ranked by demand vs tier, review-submission drafter, run live mode on 20 random apps and publish the failure rate]

## Time spent

[FILL: e.g. 7h 15m — 2h setups, 1.5h guides, 2h agent, 1h ops + README, 45m demo]

## About me

[FILL in your own words: 2–3 lines on why this role, plus 2–3 things you've built or automated with AI recently. Personal projects only.]

---

## Three things I found that an AI tool wouldn't surface on its own

These came from actually trying the setups, not from reading docs.

### 1. The cheapest supply wins are already half-done

Composio has verified Google OAuth apps for Gmail, Drive, Docs, Sheets, Slides and Calendar. But Google Forms, Google Chat, Google Contacts and Google Keep have no managed app — meaning 4 toolkits in the gap. Because Composio's existing Google projects are already through OAuth verification, adding these APIs is likely a scope addition, not a new provider registration. No new privacy policy, no new review queue, no new security assessment. The gap is real; the cost to close it may be much lower than the tier alone suggests.

This is the kind of prioritisation call the ops/supply role exists to make: same effort as adding one new app, but possibly closing four gaps at once.

### 2. Apps that have drifted — supply that looked healthy but isn't

An OAuth app can be live today and broken tomorrow if the provider changes the rules after Composio listed it. Two examples I found:

**Twitter / X:** OAuth 2.0 still works, but meaningful read access (tweets, timeline, DMs) now requires a paid API tier — $100/month Basic or higher. Any Composio toolkit that lets a developer read tweets with their own app will fail the moment a free-tier developer tries it. The managed app situation is unclear: if Composio runs one, its scopes may be capped unless on a paid plan. The guide any AI would write from the OAuth docs alone would be technically accurate and operationally useless.

**Shopify:** Public app review tightened in 2024. Protected customer data (orders, emails, addresses) now requires a separate request that cannot be filed while the app is already under review. A developer who reads the standard guide, submits for review, and *then* asks for customer data scopes will restart from zero. This is not in the main Shopify docs — it's buried in the Partner Programme policy update.

Supply health isn't just "is the OAuth app approved." It's "are the conditions under which it was approved still the conditions today."

### 3. One real setup row vs ten templated ones

The Shopify setup took 29 minutes on a free Partner account and dev store. Here is what actually happened, in order:

1. Partner account created — no approval needed, instant.
2. App created inside Partner dashboard — instant, redirect URIs accepted.
3. OAuth consent screen: Shopify does not have a Google-style consent screen. The app listing page *is* the consent surface for App Store apps.
4. First gate hit: to request `read_orders` (read access to orders), the app must go through App Store review. No self-serve path.
5. Second gate hit: `read_customers` (email, phone, address) is a protected scope. Filed separately — but the UI blocked the request because the app was already marked as "In review." You have to request protected data *before* submitting for review, or wait for the review to complete and re-open the form.
6. Stopped here (no real review submission per the brief).

The agent's guide said "submit for review to access order data." Correct. It did not say "protected customer data has a separate pre-review gate that closes once you submit." That gap is what the scorecard catches — and it's exactly the kind of thing a Composio guide would leave a developer stuck on.

---

## Run it

```
pip install -r requirements.txt
cp .env.example .env              # add your own Anthropic API key
python agent/guide_agent.py "Shopify"
python agent/scorecard.py init shopify   # then fill hands_on in setup-logs/shopify-claims.csv
python agent/scorecard.py report
python build_site.py              # writes site/
```

No credentials are in this repo. `.env` is git-ignored.
