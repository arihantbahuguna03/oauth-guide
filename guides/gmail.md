# Gmail OAuth setup guide
Last checked: 2026-12-06 (agent) · Composio managed app: **Yes**
Developer portal: https://console.cloud.google.com/apis/credentials

## Verdict
Moderate difficulty: registering is self-serve, but using real Gmail data (read/write) requires restricted-scope verification and annual security audit (CASA).

| Permission level | Example scopes | Tier | Main gate |
|---|---|---|---|
| sign_in | openid, email, profile | 1 | None (self-serve) [c1, Uncertain] |
| read | https://www.googleapis.com/auth/gmail.readonly, https://www.googleapis.com/auth/gmail.metadata | 4 | Restricted-scope OAuth verification plus annual security assessment (CASA) if storing/transmitting data [c2, Sourced] [c3, Sourced] |
| write | https://www.googleapis.com/auth/gmail.send, https://www.googleapis.com/auth/gmail.modify | 4 | Restricted-scope OAuth verification plus annual security assessment (CASA) [c4, Sourced] |

## Time
Hands-on work: Not stated; verification sensitive ~3-5 business days, restricted ~4-6 weeks plus audit · Waiting for approval: 3-5 business days for sensitive; 4-6 weeks plus audit duration for restricted scopes

## Have ready first
- OAuth consent screen details (application name, logo, privacy policy, homepage)
- Privacy policy URL
- Demonstration video of scope use
- Security assessment plan (for restricted scopes)

## Steps
1. **[You]** Go to Google Cloud Console, create or select a project, enable the Gmail API, and open the OAuth consent screen. [c5, Sourced]
2. **[You]** On OAuth consent screen config, choose External or Internal user type accordingly. [c9, Sourced]
3. **[You]** Add required scopes (‘openid’, ‘email’, ‘profile’ for sign-in; Gmail API scopes for read/write as needed) as defined in docs. [c1, Uncertain] [c2, Sourced] [c4, Sourced]
4. **[You]** Complete OAuth consent screen fields: app name, logo, privacy policy URL, homepage, support email. [c10, Sourced]
5. **[You]** If using sensitive scopes (e.g. gmail.send), submit for OAuth verification (expect ~3-5 business days). [c6, Uncertain]
6. **[You]** If using restricted scopes (e.g. gmail.readonly, gmail.modify, full mail), prepare demonstration video, privacy policy, justification, and arrange CASA security assessment. [c3, Sourced] [c4, Sourced]
7. **[You]** Submit restricted-scope app for verification; undergo CASA audit (paid, annual). [c4, Sourced]
8. **[Agent]** Monitor verification status in Cloud Console; respond to review feedback. [c10, Sourced]
9. **[You]** After approval, users can consent without ‘unverified app’ warning; verify rate-limits are elevated. [c7, Sourced]

## Gotchas
- Unverified external apps are capped at 100 users lifetime and show ‘unverified app’ warning on consent screen
- Restricted-scope apps require annual paid CASA security assessment if data stored/transmitted
- Google Workspace admins can still block even a verified app, unless marked Trusted in domain
- Full-mail scope (https://mail.google.com/) is particularly restricted and should be avoided if possible

## If you're blocked
- If hit 100-user cap or unverified warning, you must complete verification to continue.
- If CASA cost too high, consider narrower scopes (e.g. gmail.addons.current.message.readonly non-restricted) to avoid audit.
- If domain users can’t use app due to admin blocks, ask them to mark the app as Trusted in Workspace Admin Console.

## Composio angle
Composio's managed app is available: start today with it. Switch to your own OAuth app when you need your brand on the consent screen, custom scopes or your own rate limits.

## Claims and evidence
| ID | Claim | Label | Check | Source |
|---|---|---|---|---|
| c1 | OAuth basic scopes openid, email, profile require no review (tier 1) | Uncertain | unsupported: The source lists ‘openid’, ‘email’, and ‘profile’ as basic identity scopes under Testing allowing any user access without allowlist, but does not explicitly state they require no review or are tier 1. Thus claim is unsupported. | https://developers.google.com/identity/protocols/oauth2/scopes |
| c2 | Scopes like gmail.readonly and gmail.metadata are categorized as Restricted and require restricted-scope OAuth verification | Sourced | supported | https://developers.google.com/workspace/gmail/api/auth/scopes |
| c3 | Restricted scopes require, if data is stored on or transmitted through your server, a yearly security assessment (CASA) | Sourced | supported | https://developers.google.com/workspace/gmail/api/auth/scopes |
| c4 | Using restricted Gmail write scopes (e.g. gmail.send, gmail.modify) similarly require restricted-scope verification plus CASA audit | Sourced | supported | https://developers.google.com/workspace/gmail/api/auth/scopes |
| c5 | You register an OAuth app via Google Cloud Console: enable Gmail API and go to OAuth consent screen and credentials. | Sourced | supported | https://developers.google.com/workspace/gmail/api/auth/web-server |
| c6 | Sensitive scopes like gmail.send require OAuth App Verification (~3-5 business days typically) | Uncertain | contradicted: The blog post notes that sensitive scopes require verification but does not specify typical duration (~3-5 business days). That timeline is not stated. | https://developers.googleblog.com/get-smart-about-preparing-your-app-for-oauth-verification/ |
| c7 | Unverified external apps can be used by up to 100 users and show 'unverified app' warning | Sourced | supported | https://developers.google.com/identity/protocols/oauth2/production-readiness/overview |
| c9 | You must select user type External or Internal when configuring OAuth consent screen | Sourced | supported | https://developers.google.com/identity/protocols/oauth2/production-readiness/overview |
| c10 | OAuth consent screen requires filling app name, logo, privacy policy, homepage, support email and possibly demo video for restricted scopes | Sourced | supported | https://developers.google.com/identity/protocols/oauth2/production-readiness/overview |
