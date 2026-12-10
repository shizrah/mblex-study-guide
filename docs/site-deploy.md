# Automatic site deploy

When the `Validate content` check passes on `main`, the **Deploy site** workflow (`.github/workflows/deploy-site.yml`) builds the guide and the agent dashboard and pushes them to `shizrah/shizrah_dev`. That repo's own Pages workflow then publishes https://shizrah.github.io/shizrah_dev/mblex-study-guide/ about a minute later. Nobody needs to open a site PR any more.

It's a plain GitHub Actions workflow, not an AI agent: the job is the same every time, so it runs in about a minute, costs nothing and doesn't count toward the agents' daily run cap.

## What it does

1. Waits for `Validate content` to pass on a push to `main` (PR checks don't deploy).
2. Checks out that exact commit, runs `validate.py`, `build.py` and `build_dashboard.py --snapshot`.
3. Runs `scripts/deploy_site.py`, which copies the guide (adding the `noindex` robots tag) and the dashboard into the site repo and writes `mblex-study-guide/deploy.json`, the deploy record: which commit is live, when it was built, the CI run, and the last 30 deploys.
4. Commits as `mblex-deploy[bot]` and pushes to `shizrah_dev` `main`, retrying with a rebase if another push got there first.

Deploys run one at a time. You can also run it by hand: **Actions → Deploy site → Run workflow**.

The agent dashboard's **Live site** section follows each commit through merged → CI on main → build and push → Pages deploy → live, and warns when `main` is ahead of what the site serves.

## One-time setup: the deploy token (owner only)

The workflow needs permission to push to `shizrah_dev`. Create a fine-grained personal access token that can only write to that one repo, and store it as a secret in `mblex-study-guide`. Until the secret exists, the workflow runs, skips the push and leaves a warning on the run.

1. On GitHub, open your profile picture menu → **Settings** → **Developer settings** (bottom of the left sidebar) → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**.
2. **Token name:** `mblex site deploy`. **Expiration:** pick a date (GitHub allows up to a year; set a calendar reminder to renew).
3. **Resource owner:** `shizrah`. **Repository access:** **Only select repositories** → `shizrah/shizrah_dev`.
4. **Permissions** → **Repository permissions** → **Contents:** **Read and write**. (Metadata: Read-only is added automatically.) Leave everything else at No access.
5. **Generate token** and copy it. GitHub shows it once.
6. Open `shizrah/mblex-study-guide` → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**.
7. **Name:** `SITE_DEPLOY_TOKEN`. **Secret:** paste the token. **Add secret**.

8. Record the expiry date: edit [`dashboard/agents.json`](../dashboard/agents.json) and set `deploy.tokenExpires` to the date from step 2, as `"YYYY-MM-DD"`. GitHub never tells workflows when a token expires, so this is what the reminder works from.

### Check it works

- Open **Actions → Deploy site → Run workflow** (branch `main`). The run should go green with a "Site deploy" summary, a new `mblex: deploy <commit>` commit should appear in `shizrah_dev`, and its Pages run should follow.
- On the dashboard, the **Live site** steps should all turn green and say the site serves the latest commit.

### Risks and renewal

- **Reminder:** the **Deploy token reminder** workflow (`.github/workflows/token-reminder.yml`, Mondays and whenever `dashboard/agents.json` changes on main) keeps one open issue labelled `deploy-token` while the secret is missing, the expiry date isn't recorded, or the token expires within `deploy.renewDays` (30) days, and closes it once that's fixed. GitHub emails you about new issues in your repo. The dashboard's **Deploy token** panel shows the same, plus whether the last deploy actually pushed.

- The token can change files in `shizrah_dev` only. It can't touch other repos or settings. Secrets aren't passed to workflows from forks.
- When the token expires, deploys fail at the checkout step and the dashboard shows main getting ahead of the live site. Generate a new token the same way and update the secret.
- Every deploy adds a commit to `shizrah_dev` with the ~4 MB guide. That's fine for months, but if the repo gets large, the site repo could switch to publishing from an artifact instead.
