# AP Profile Card Engine

This repository renders a small set of self-hosted SVG cards from the public GitHub profile.

## Cards

- \`BRAND/cards/overview.svg\` — public profile snapshot.
- \`BRAND/cards/stats.svg\` — contribution and repository metrics.
- \`BRAND/cards/languages.svg\` — language byte totals across public owned repositories.
- \`BRAND/cards/contributions.svg\` — the actual GitHub contribution calendar.

## Data integrity

The renderer queries GitHub GraphQL with the workflow's \`GITHUB_TOKEN\`. It does not scrape the achievements page and does not generate sample values. If the API is unavailable, the cards show an explicit unavailable state instead of invented metrics.

Language percentages are calculated from the language byte counts returned for the first 100 public repositories owned by the account. They are an estimate of this visible repository sample, not a claim about all code ever written. The activity card shows only supported recent public event types (up to five); it is not a complete contribution history. The featured-project card uses a short curated list and displays live repository metadata for matches returned by GitHub.

## Automation

The workflow runs daily at 06:47 India Standard Time and can also be started manually from **Actions → Refresh AP Profile Cards → Run workflow**.

The workflow needs only the repository's built-in \`GITHUB_TOKEN\` with \`contents: write\`; no personal access token or external service is required.

## Local run

\`\`\`bash
GITHUB_TOKEN=your_token GITHUB_USERNAME=ashutoshpalhare python .github/scripts/render_profile_cards.py
\`\`\`

A fine-grained token is only needed for local runs and should have public repository read access. Never commit tokens.
