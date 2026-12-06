# Slack OAuth setup guide
Last checked: 2026-12-06 (agent) · Composio managed app: **Yes**
Developer portal: https://api.slack.com/apps

## Verdict
Registering a Slack OAuth app is straightforward (tier 2-3 depending on scope), but getting approval for wide distribution requires review and preparation.

| Permission level | Example scopes | Tier | Main gate |
|---|---|---|---|
| sign_in | openid, email, profile | 1 | No review needed; self-serving via Sign in with Slack OpenID flow [c5, Sourced] |
| read | channels:read, users:read | 2 | Scopes work now, but 'unapproved_scope' error if published app requests scopes not reviewed [c0, Sourced] [c1, Sourced] |
| write | chat:write, chat:write.public | 2 | Same as read: publish-scope review required in distribution workflow [c0, Sourced] [c1, Sourced] |

## Time
Hands-on work: Not stated explicitly in docs · Waiting for approval: Preliminary review up to 10 business days; functional review up to 10 weeks for new submissions (6 weeks for updates)

## Have ready first
- App fully functional and installable on a non-development workspace
- Test account credentials for your service (or free trial)
- Demo video showing full install, OAuth flow, setup, usage, uninstall
- App listing information and documentation
- Security & compliance information for Marketplace listing

## Steps
1. **[You]** Go to https://api.slack.com/apps and click 'Create New App', choose a name and a development Slack workspace [c2, Uncertain]
2. **[You]** In your app settings, under OAuth & Permissions, add required bot or user scopes like chat:write, channels:read, users:read [c3, Sourced]
3. **[You]** Configure Redirect URL(s) matching your OAuth redirect endpoint (must be HTTPS) [c4, Sourced]
4. **[Agent]** Help draft Add to Slack URL: `https://slack.com/oauth/v2/authorize?client_id=...&scope=...&user_scope=...&redirect_uri=...` [c0, Sourced]
5. **[You]** Install the app to your workspace via 'Install to Workspace' button and test OAuth flow [c6, Sourced]
6. **[You]** If distributing broadly, go to 'Manage Distribution' and submit to Marketplace: ensure at least 10 active installs; provide listing, test credentials, demo video, security info [c7, Sourced]
7. **[You]** Wait for preliminary review (up to 10 business days), address feedback, then wait functional review (up to 10 weeks) [c8, Sourced]
8. **[You]** Upon approval, publish app; any further changes (scopes, redirect URI) require re-submission and new review [c9, Sourced]

## Gotchas
- Mixing Sign in with Slack scopes (`openid`, etc.) with regular app scopes in one OAuth flow is invalid; must use separate flows
- Scopes are additive on re-install; to remove, you must revoke tokens completely
- Adding scopes post-publish without re-submission breaks install link and users cannot install
- Marketplace requires app installed on ≥10 active workspaces (used in past 28 days) before submission

## If you're blocked
- If you hit ‘unapproved_scope’ when installing a published app, submit those scopes via Marketplace review
- If submission fails preliminary review, address missing listing info, broken install/test flow, and resubmit (timeline resets)
- If blocked due to too few workspace installs, recruit testers to install to reach 10 active workspaces before submitting

## Composio angle
Composio's managed app is available: start today with it. Switch to your own OAuth app when you need your brand on the consent screen, custom scopes or your own rate limits.

## Claims and evidence
| ID | Claim | Label | Check | Source |
|---|---|---|---|---|
| c0 | Slack apps use v2 OAuth flow where unapproved scopes cause ‘unapproved_scope’ errors for published apps | Sourced | supported | https://docs.slack.dev/authentication/installing-with-oauth/ |
| c1 | Scopes must be reviewed to be approved for published apps; work for self-install but trigger errors when published without review | Sourced | supported | https://docs.slack.dev/authentication/installing-with-oauth/ |
| c2 | You create a Slack app via https://api.slack.com/apps Create New App under a workspace | Uncertain | unsupported: The referenced Oracle PDF does not include the specified text about creating a Slack app via https://api.slack.com/apps Create New App under a workspace (or it is not accessible in the excerpt provided). Article covers adapter usage, not Slack app creation steps. | https://docs.oracle.com/en/cloud/paas/application-integration/slack-adapter/using-slack-adapter-oracle-integration-3.pdf#page=8 |
| c3 | Scopes are added under OAuth & Permissions: Bot Token Scopes or User Token Scopes like chat:write or channels:read | Sourced | supported | https://docs.slack.dev/app-management/quickstart-app-settings/ |
| c4 | Redirect URLs must be configured under OAuth settings and must be HTTPS | Sourced | supported | https://docs.slack.dev/authentication/installing-with-oauth/ |
| c5 | Sign in with Slack uses OpenID flow with scopes openid, email, profile, separate from typical OAuth scopes | Sourced | supported | https://docs.slack.dev/authentication/sign-in-with-slack/ |
| c6 | You can install the app to a development workspace via ‘Install to Workspace’ to test OAuth | Sourced | supported | https://docs.slack.dev/app-management/quickstart-app-settings/ |
| c7 | Marketplace submission requires listing info, test credentials, demo video, and that app is installable; also security & compliance info | Sourced | supported | https://docs.slack.dev/slack-marketplace/slack-marketplace-review-guide/ |
| c8 | Preliminary review takes up to 10 business days; functional review up to 10 weeks for new submissions, 6 weeks for updates | Sourced | supported | https://docs.slack.dev/slack-marketplace/slack-marketplace-review-guide/ |
| c9 | Once published, configuration changes require re-submission; cannot change scopes, redirects without review | Sourced | supported | https://docs.slack.dev/slack-marketplace/slack-marketplace-review-guide/ |
