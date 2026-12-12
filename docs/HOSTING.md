# Make Life OS private (about 15 minutes)

Right now the repo and the live page are public: anyone with the link can see your heart rate and HRV. This checklist moves the app behind a login. Do the steps in order. Cloudflare changes its screens now and then, so the wording may differ slightly.

## Before you start
1. Merge the working branch into `main` (ask Claude to open a pull request, or run `git checkout main && git merge claude/life-os-dashboard-zxi8mu && git push`).
2. Have your Cloudflare login ready. A free account is enough: https://dash.cloudflare.com/sign-up

## Set up the private site
1. In Cloudflare, go to **Workers & Pages**, then **Create**, then the **Pages** tab, then **Connect to Git**.
2. Choose the `life-os-prime` repo. Production branch: `main`. Leave the build command empty. Set the output directory to `/`. Click **Save and Deploy**.
3. Open the project's **Settings**, find **Access policy** (it may say "Enable access policy" or send you to Zero Trust), and turn it on. Make sure it covers both the production address and preview addresses.
4. Add a policy: **Allow**, rule **Emails**, and enter your own email address only. Login method: **One-time PIN**. Set the session length to 1 month.
5. Open the site address in a **private browser window**. Expected: a Cloudflare login page asking for your email, not the dashboard. Enter your email, type the code you receive, and confirm the dashboard loads.
6. On your iPhone, open the site in Safari, tap Share, then **Add to Home Screen**.

## Only after step 5 works: make GitHub private
1. GitHub repo, **Settings**, **Danger zone**, **Change visibility**, **Make private**.
2. **Settings**, **Pages**, and unpublish the old GitHub Pages site.
3. Cloudflare keeps deploying because you connected it directly to the repo.

## What this does not fix
- Your Garmin data (heart rate, HRV, sleep) has been in the public repo's history since November 2026. Anyone who copied the repo before it went private still has that. It is low risk, but it can't be undone.
- Cloudflare can technically see the files it serves. Your future money data never touches Cloudflare: it is encrypted on your phone only.

## Keeping vitals fresh
On your Mac, in the project folder:
```
python3 sync_garmin.py --push
```
Cloudflare redeploys within a minute or two. If Garmin says login failed, run `python3 garmin_login.py` first.
