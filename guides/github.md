# GitHub OAuth setup guide
Last checked: 2026-12-06 (agent) · Composio managed app: **Yes**
Developer portal: https://github.com/settings/developers

## Verdict
The easiest of the four. You create an OAuth app in developer settings and it works immediately, with no provider review to go public. The only real choice is OAuth app vs the newer, more granular GitHub App.

| Permission level | Example scopes | Tier | Main gate |
|---|---|---|---|
| sign_in | (no scope), read:user, user:email | 1 | Self-serve. Sign-in with no scope or basic user scopes needs no review [gh1, Sourced] [gh2, Sourced] |
| read | repo (read), read:org, read:user | 1 | Scopes are granted on user authorization; no provider review to read [gh3, Sourced] |
| write | repo, workflow, admin:repo_hook | 1 | Write scopes also self-serve; the user consents on the authorization screen [gh3, Sourced] [gh4, Sourced] |

## Time
Hands-on work: ~10 min to a working OAuth app · Waiting for approval: None for a working app. Only a Marketplace listing (optional) is reviewed by GitHub

## Have ready first
- A GitHub account
- Your app's homepage URL
- An authorization callback URL (OAuth apps allow only one; GitHub Apps allow several)

## Steps
1. **[Agent]** Decide OAuth app vs GitHub App: GitHub recommends GitHub Apps for fine-grained, per-repository permissions and short-lived tokens [gh5, Sourced]
2. **[You]** Go to Settings > Developer settings > OAuth Apps > New OAuth App [gh1, Sourced]
3. **[You]** Set the homepage URL and the single authorization callback URL [gh6, Sourced]
4. **[You]** Register the app and copy the client ID and client secret [gh1, Sourced]
5. **[Agent]** Pick the minimal scopes the integration needs; broad scopes like repo grant full repository access [gh4, Sourced] [gh7, Sourced]
6. **[You]** Test the authorization flow; the requested scopes are shown to the user on the consent screen [gh2, Sourced]
7. **[You]** Optional: submit a GitHub Marketplace listing only if you want to be listed. The working app does not need it [gh8, Uncertain]

## Gotchas
- An OAuth app allows only one callback URL; a GitHub App allows several. Choosing OAuth can force a redesign later
- OAuth scopes are coarse: repo grants full read/write to all of a user's repositories, public and private
- GitHub Apps use fine-grained permissions and short-lived tokens, and are the recommended path for most new integrations

## If you're blocked
- Scope too broad for review-conscious users: switch to a GitHub App with per-repository, fine-grained permissions
- Need multiple callback URLs or to act independently of a user: use a GitHub App, not an OAuth app
- Org blocks the app: an organization owner must approve OAuth apps and GitHub App installations that need org access

## Composio angle
Composio's managed app is available: start today with it. Switch to your own OAuth app when you need your brand on the consent screen, custom scopes or your own rate limits.

## Claims and evidence
| ID | Claim | Label | Check | Source |
|---|---|---|---|---|
| gh1 | You create an OAuth app under Settings > Developer settings > OAuth Apps > New OAuth App | Sourced | supported | https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/creating-an-oauth-app |
| gh2 | Requested scopes are displayed to the user on the authorization form | Sourced | supported | https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/scopes-for-oauth-apps |
| gh3 | Scopes limit access for OAuth tokens and do not grant permission beyond what the user already has | Sourced | supported | https://docs.github.com/apps/oauth-apps/building-oauth-apps |
| gh4 | The repo scope grants full access to repositories including repository hooks | Sourced | supported | https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/scopes-for-oauth-apps |
| gh5 | GitHub recommends GitHub Apps over OAuth apps: fine-grained permissions, per-repo access, short-lived tokens | Sourced | supported | https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/differences-between-github-apps-and-oauth-apps |
| gh6 | An OAuth app can have only one callback URL, unlike a GitHub App | Sourced | supported | https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/creating-an-oauth-app |
| gh7 | Best practice is to request only the minimal scopes the app needs | Sourced | supported | https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/best-practices-for-creating-an-oauth-app |
| gh8 | A working OAuth app needs no GitHub review; only an optional Marketplace listing is reviewed | Uncertain | unsupported: Docs describe self-serve creation but do not state a single explicit 'no review' line; inferred from the absence of any review gate for non-listed apps | https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/differences-between-github-apps-and-oauth-apps |
