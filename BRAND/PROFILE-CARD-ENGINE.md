# AP Profile Card Engine

This repository uses lightweight, self-hosted SVG artwork for the profile README.

## Static brand artwork

- `BRAND/assets/ap-hero.svg` — profile identity banner.
- `BRAND/assets/skills-map.svg` — categorized technology stack. Technologies are listed once across four groups; no external icon CDN is required.
- `BRAND/assets/build-stack.svg` — product engineering workflow illustration.

## Generated GitHub cards

- `BRAND/cards/overview.svg` — public profile snapshot.
- `BRAND/cards/stats.svg` — contribution and repository metrics.
- `BRAND/cards/languages.svg` — language byte totals across public owned repositories.
- `BRAND/cards/contributions.svg` — the actual GitHub contribution calendar.
- `BRAND/cards/activity.svg` — up to five supported recent public event types.
- `BRAND/cards/projects.svg` — curated featured repositories with live metadata.

## Data integrity

The renderer queries GitHub GraphQL with the workflow's `GITHUB_TOKEN`. It does not scrape the achievements page or generate sample values. If the API is unavailable, generated cards show an explicit unavailable state instead of invented metrics.

Language percentages are calculated from the language byte counts returned for the first 100 public repositories owned by the account. They describe this visible repository sample, not all code ever written. The activity card is based on GitHub's recent public events endpoint; it is not a complete contribution history. The featured-project card uses a curated list and displays repository metadata returned by GitHub.

## Automation

The workflow runs daily at 06:47 India Standard Time and can also be started manually from **Actions → Refresh AP Profile Cards → Run workflow**.

The workflow needs only the repository's built-in `GITHUB_TOKEN` with `contents: write`; no personal access token or external service is required.

## Local run

```bash
GITHUB_TOKEN=your_token GITHUB_USERNAME=ashutoshpalhare python .github/scripts/render_profile_cards.py
```

A fine-grained token is only needed for local runs and should have public repository read access. Never commit tokens.


The technology stack artwork uses a self-hosted graphite/orange SVG layout with four categorized panels and 31 deduplicated technology labels. It has no external image or icon dependencies.
