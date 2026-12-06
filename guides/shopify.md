# Shopify OAuth setup guide
Last checked: 2026-12-06 (agent) · Composio managed app: **No**
Developer portal: https://shopify.dev/docs/apps

## Verdict
Moderately straightforward: you self-serve register and configure in the Dev Dashboard or via CLI, but public distribution and some scopes require review or Shopify approval.

| Permission level | Example scopes | Tier | Main gate |
|---|---|---|---|
| sign_in | unauthenticated_read_content | 1 | self-serve sign-in via Storefront/unauthenticated scopes [c2, Sourced] |
| read | read_products, read_orders | 1 | no review for basic read scopes on dev/public apps [c3, Sourced] |
| write | write_products, write_orders | 1 | write includes read; still self-serve unless protected customer data or special scopes [c4, Uncertain] |
| read (historical) | read_all_orders | 3 | Shopify approval needed before declaring read_all_orders [c5, Sourced] |
| write (protected customer data) | write_orders with protected customer data | 3 | Protected customer data approval before public use [c6, Sourced] |

## Time
Hands-on work: Not stated in docs · Waiting for approval: App Store review time is not stated by Shopify

## Have ready first
- Partner account
- App listing details (icon 1200×1200 PNG/JPEG, app URLs, redirect URLs)
- Privacy policy URL if needed
- Emergency contact info
- Protected customer data justification if applicable

## Steps
1. **[You]** Log into your Shopify Partner account and open the Dev Dashboard, then click Apps → Create app to register your OAuth app [c2, Sourced] [c11, Sourced]
2. **[You]** In the app settings, configure redirect URLs, App URL, allowed redirection URLs, and upload app icon (1200×1200 PNG/JPEG), set API contact and emergency contact [c1, Sourced] [c1, Sourced] [c1, Sourced]
3. **[You]** In your app’s shopify.app.toml (via CLI) or in the Dev Dashboard app version, declare needed scopes under [access_scopes] → scopes (and optional_scopes if dynamic) [c3, Sourced] [c2, Sourced]
4. **[You]** Deploy the app (shopify app deploy or release a version in Dev Dashboard) so that scopes take effect [c3, Sourced]
5. **[You]** If using write access to older orders, request Shopify approval for read_all_orders via Access requests in Dev Dashboard [c5, Sourced]
6. **[You]** If accessing protected customer data, complete protected customer data request form before app installation or public listing [c6, Sourced]
7. **[You]** Test OAuth install flow: merchant sees grant screen and your App URL and redirect URLs load correctly, billing should use Shopify billing if distributing [c4, Uncertain] [c1, Sourced]
8. **[You]** If planning public distribution on Shopify App Store, prepare listing (language, description, privacy, compliance webhooks, listing, icon) then submit app for review [c1, Sourced] [c1, Sourced]

## Gotchas
- write scopes include read; declaring redundant read in optional_scopes fails deployment
- ‘read_all_orders’ doesn’t work standalone -- must pair with read_orders/write_orders and get approval
- Protected customer data fields are redacted unless approved for public app

## If you're blocked
- If 'read_all_orders' is blocked, submit justification via Access requests → Read all orders dialog
- If protected customer data blocked, visit Access requests → Protected customer data form and justify use

## Composio angle
No Composio managed app: every developer must register their own. This is a supply gap.

## Claims and evidence
| ID | Claim | Label | Check | Source |
|---|---|---|---|---|
| c1 | App icon must be 1200×1200 PNG or JPEG; provide App URL, redirect URLs, API contact and emergency contact info before listing | Sourced | supported | https://shopify.dev/docs/apps/launch/app-store-review/submit-app-for-review?locale=en |
| c2 | You register an app by logging into the Dev Dashboard and selecting Apps → Create app | Sourced | supported | https://cdn.cdata.com/help/FON/mcp/pg_oauthcustomappcreate.htm |
| c3 | Scopes like read_products and write_products are declared under [access_scopes] in your shopify.app.toml or in Dev Dashboard app version | Sourced | supported | https://shopify.dev/docs/apps/build/authentication-authorization/manage-access-scopes |
| c4 | Write access scopes include read, and OAuth install flow must work and billing use Shopify billing when submitted | Uncertain | unsupported: While write scopes include read access, and OAuth flow must work, there is no mention of requiring Shopify billing upon submission in the 'pass app review' context; billing requirements are covered under app store listing and billing best practices, not explicitly in that phrasing. | https://shopify.dev/docs/apps/launch/pass-app-review |
| c5 | Scope read_all_orders requires Shopify approval before declaring it | Sourced | supported | https://shopify.dev/docs/api/usage/access-scopes |
| c6 | Accessing protected customer data in public apps requires completing protected customer data access request and approval | Sourced | supported | https://shopify.dev/docs/apps/build/authentication-authorization/manage-access-scopes |
| c11 | Your app’s client ID (API key) and client secret are available in Dev Dashboard under app settings | Sourced | supported | https://shopify.dev/docs/apps/build/authentication-authorization/manage-credentials |
