#!/usr/bin/env python3
"""Render AP's profile cards from live GitHub data. Never invent fallback metrics."""
from __future__ import annotations

import html
import json
import os
import sys
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "BRAND" / "cards"
USERNAME = os.getenv("GITHUB_USERNAME", "ashutoshpalhare")
TOKEN = os.getenv("GITHUB_TOKEN", "")
BG = "#101010"
PANEL = "#171717"
BORDER = "#34302d"
TEXT = "#f4f1ed"
MUTED = "#aaa39d"
ORANGE = "#ff7139"
PALETTE = ["#24211f", "#71351f", "#a94a24", "#df642d", "#ff914d"]


def request_json(url: str, *, method: str = "GET", payload: dict | None = None) -> dict:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "AP-Profile-Card-Engine"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    data = json.dumps(payload).encode() if payload is not None else None
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.loads(response.read().decode())


QUERY = """
query($login: String!) {
  user(login: $login) {
    name login bio avatarUrl followers { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount color } }
      }
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoriesWithContributedCommits
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC,
      orderBy: {field: UPDATED_AT, direction: DESC}) {
      nodes {
        name description url homepageUrl updatedAt stargazerCount forkCount
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def load_data() -> tuple[dict | None, str | None]:
    if not TOKEN:
        return None, "Missing GITHUB_TOKEN"
    try:
        result = request_json(
            "https://api.github.com/graphql",
            method="POST",
            payload={"query": QUERY, "variables": {"login": USERNAME}},
        )
        if result.get("errors"):
            return None, "GitHub GraphQL returned an error"
        user = (result.get("data") or {}).get("user")
        if not user:
            return None, "GitHub profile data unavailable"
        return user, None
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return None, f"GitHub API unavailable ({type(exc).__name__})"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def shell(title: str, subtitle: str, body: str, height: int = 250) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" viewBox="0 0 1100 {height}" role="img" aria-labelledby="title desc">
<title id="title">{esc(title)}</title><desc id="desc">{esc(subtitle)}</desc>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#1b1918"/><stop offset="1" stop-color="#0b0b0b"/></linearGradient>
<linearGradient id="accent"><stop stop-color="#ffb15c"/><stop offset="1" stop-color="#e94f1c"/></linearGradient>
<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#fff" stroke-opacity=".035"/></pattern></defs>
<rect width="1100" height="{height}" rx="22" fill="url(#bg)"/><rect width="1100" height="{height}" rx="22" fill="url(#grid)"/>
<path d="M32 54H1068" stroke="{BORDER}"/><rect x="32" y="29" width="4" height="15" rx="2" fill="url(#accent)"/>
<text x="50" y="42" fill="{TEXT}" font-family="Arial,Helvetica,sans-serif" font-size="17" font-weight="700" letter-spacing="1.4">{esc(title.upper())}</text>
<text x="1068" y="42" fill="{MUTED}" text-anchor="end" font-family="Arial,Helvetica,sans-serif" font-size="11">{esc(subtitle)}</text>
{body}
<text x="32" y="{height-18}" fill="#706a65" font-family="Arial,Helvetica,sans-serif" font-size="10" letter-spacing="1.4">AP / DIGITAL HEADQUARTERS</text>
<text x="1068" y="{height-18}" fill="#706a65" text-anchor="end" font-family="Arial,Helvetica,sans-serif" font-size="10">GITHUB API SNAPSHOT · {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}</text>
</svg>'''


def unavailable(title: str, reason: str) -> str:
    body = f'<text x="550" y="125" fill="{ORANGE}" text-anchor="middle" font-size="22" font-family="Arial">DATA TEMPORARILY UNAVAILABLE</text><text x="550" y="158" fill="{MUTED}" text-anchor="middle" font-size="14" font-family="Arial">{esc(reason)}</text><text x="550" y="190" fill="#777" text-anchor="middle" font-size="12" font-family="Arial">No sample or fabricated metrics are shown.</text>'
    return shell(title, "SOURCE STATUS", body)


def render_stats(user: dict) -> str:
    c = user["contributionsCollection"]
    calendar = c["contributionCalendar"]
    repos = user["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos)
    items = [
        ("CONTRIBUTIONS", calendar["totalContributions"], "in the last year"),
        ("COMMITS", c["totalCommitContributions"], "in the last year"),
        ("PULL REQUESTS", c["totalPullRequestContributions"], "contributions"),
        ("ISSUES", c["totalIssueContributions"], "contributions"),
        ("PUBLIC REPOS", len(repos), "owned repositories"),
        ("STARS EARNED", stars, "across owned repos"),
    ]
    blocks = []
    for i, (label, value, note) in enumerate(items):
        x = 55 + (i % 3) * 350
        y = 105 + (i // 3) * 82
        blocks.append(f'<rect x="{x}" y="{y}" width="320" height="65" rx="12" fill="{PANEL}" stroke="{BORDER}"/><text x="{x+18}" y="{y+23}" fill="{MUTED}" font-size="11" letter-spacing="1" font-family="Arial">{label}</text><text x="{x+18}" y="{y+51}" fill="{TEXT}" font-size="25" font-weight="700" font-family="Arial">{value:,}</text><text x="{x+298}" y="{y+49}" fill="#827a73" text-anchor="end" font-size="10" font-family="Arial">{note}</text>')
    return shell("Contribution & Repository Metrics", "VERIFIED GRAPHQL COUNTS", "".join(blocks), 300)


def render_languages(user: dict) -> str:
    totals: Counter[str] = Counter()
    colors: dict[str, str] = {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            totals[name] += edge["size"]
            colors[name] = edge["node"].get("color") or ORANGE
    top = totals.most_common(7)
    if not top:
        return unavailable("Language Footprint", "No public language data returned")
    total = sum(v for _, v in top) or 1
    rows = []
    for i, (name, size) in enumerate(top):
        y = 94 + i * 24
        pct = size / total * 100
        width = 610 * pct / 100
        color = colors.get(name, ORANGE)
        rows.append(f'<text x="55" y="{y+12}" fill="{TEXT}" font-size="13" font-family="Arial">{esc(name)}</text><rect x="250" y="{y}" width="610" height="13" rx="6" fill="#2a2725"/><rect x="250" y="{y}" width="{width:.1f}" height="13" rx="6" fill="{esc(color)}"/><text x="900" y="{y+12}" fill="{MUTED}" font-size="12" font-family="Arial">{pct:.1f}%</text>')
    return shell("Language Footprint", "PUBLIC OWNED REPOSITORIES · BY CODE SIZE", "".join(rows), 290)


def render_contributions(user: dict) -> str:
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-52:]
    cells = []
    for wi, week in enumerate(weeks):
        for day in week["contributionDays"]:
            count = day["contributionCount"]
            level = 0 if count == 0 else min(4, 1 + count // 4)
            color = PALETTE[level]
            x, y = 54 + wi * 18, 91 + datetime.fromisoformat(day["date"]).weekday() * 18
            cells.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{color}"><title>{esc(day["date"])}: {count} contributions</title></rect>')
    total = cal["totalContributions"]
    crane = '<g stroke="#ff9a58" fill="none" stroke-width="2" opacity=".9"><path d="M1000 72V92M982 72H1018M1000 72l-10-10M1000 72l10-10"/><circle cx="1000" cy="62" r="4" fill="#ff7139"/></g>'
    label = f'<text x="54" y="78" fill="{TEXT}" font-size="19" font-family="Arial" font-weight="700">{total:,} contributions</text><text x="1045" y="78" fill="{MUTED}" font-size="11" text-anchor="end" font-family="Arial">LAST 52 WEEKS</text>'
    legend = '<text x="850" y="222" fill="#999" font-size="10" font-family="Arial">LESS</text>'
    for i, color in enumerate(PALETTE):
        legend += f'<rect x="{885+i*20}" y="211" width="12" height="12" rx="3" fill="{color}"/>'
    legend += '<text x="1000" y="222" fill="#999" font-size="10" font-family="Arial">MORE</text>'
    return shell("Contribution Universe", "REAL CONTRIBUTION CALENDAR", label + crane + "".join(cells) + legend, 250)


def render_overview(user: dict) -> str:
    name = user.get("name") or user["login"]
    bio = user.get("bio") or "Building useful digital products, one iteration at a time."
    followers = user.get("followers", {}).get("totalCount", 0)
    repos = user["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos)
    body = f'''<text x="55" y="112" fill="{ORANGE}" font-size="12" font-family="Arial" letter-spacing="2">BUILDER PROFILE</text>
<text x="55" y="155" fill="{TEXT}" font-size="34" font-weight="700" font-family="Arial">{esc(name)}</text>
<text x="55" y="184" fill="{MUTED}" font-size="14" font-family="Arial">{esc((bio[:76].rstrip() + "…") if len(bio) > 76 else bio)}</text>
<text x="55" y="224" fill="{TEXT}" font-size="13" font-family="Arial">{len(repos)} public owned repositories</text>
<text x="330" y="224" fill="{TEXT}" font-size="13" font-family="Arial">{stars} stars</text>
<text x="500" y="224" fill="{TEXT}" font-size="13" font-family="Arial">{followers} followers</text>
<circle cx="930" cy="145" r="74" stroke="{ORANGE}" stroke-opacity=".3"/><circle cx="930" cy="145" r="54" stroke="{ORANGE}" stroke-opacity=".5" stroke-dasharray="4 7"/><path d="M930 100l35 20v50l-35 20-35-20v-50z" stroke="url(#accent)" stroke-width="2"/><path d="m913 146 13 13 24-29" stroke="{ORANGE}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'''
    return shell("AP / Builder Overview", "PUBLIC GITHUB PROFILE", body, 275)



FEATURED_PROJECTS = [
    ("craftc", "C / C++ LEARNING", "A beginner-focused C/C++ learning platform."),
    ("RepoLens", "GITHUB DEVELOPER TOOL", "Explore repositories, branches, files, and activity."),
    ("verse", "VISUAL WEB EXPERIENCE", "AP VERSE — a client-side visual gallery."),
    ("SmritiTab", "BROWSER PRODUCTIVITY", "A customizable new-tab productivity workspace."),
]


def load_featured_projects() -> tuple[list[dict] | None, str | None]:
    projects = []
    for name, kind, summary in FEATURED_PROJECTS:
        try:
            repo = request_json(f"https://api.github.com/repos/{USERNAME}/{name}")
            repo["_profile_kind"] = kind
            repo["_profile_summary"] = summary
            projects.append(repo)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                continue
            return None, f"Repository metadata unavailable (HTTP {exc.code})"
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
            return None, f"Repository metadata unavailable ({type(exc).__name__})"
    return projects, None


def load_activity() -> tuple[list[dict] | None, str | None]:
    try:
        events = request_json(
            f"https://api.github.com/users/{USERNAME}/events/public?per_page=30"
        )
        if not isinstance(events, list):
            return None, "GitHub returned an unexpected events response"
        return events, None
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return None, f"Public activity unavailable ({type(exc).__name__})"


def event_label(event: dict) -> tuple[str, str] | None:
    kind = event.get("type", "")
    payload = event.get("payload") or {}
    if kind == "PushEvent":
        commits = payload.get("commits") or []
        count = max(len(commits), payload.get("size") or 0, payload.get("distinct_size") or 0)
        detail = f"Pushed {count} commit{'s' if count != 1 else ''}" if count else "Pushed repository updates"
        if commits and commits[0].get("message"):
            detail += f" · {commits[0]['message'].splitlines()[0][:58]}"
        return "PUSH", detail
    if kind == "PullRequestEvent":
        pr = payload.get("pull_request") or {}
        return "PULL REQUEST", f"{payload.get('action', 'updated').title()} · {(pr.get('title') or 'Pull request')[:70]}"
    if kind == "IssuesEvent":
        issue = payload.get("issue") or {}
        return "ISSUE", f"{payload.get('action', 'updated').title()} · {(issue.get('title') or 'Issue')[:70]}"
    if kind == "IssueCommentEvent":
        issue = payload.get("issue") or {}
        return "DISCUSSION", f"Commented · {(issue.get('title') or 'Issue discussion')[:70]}"
    if kind == "CreateEvent":
        ref_type = payload.get("ref_type") or "repository item"
        return "CREATED", f"Created {ref_type} · {(payload.get('ref') or payload.get('description') or '')[:55]}"
    if kind == "ReleaseEvent":
        release = payload.get("release") or {}
        return "RELEASE", f"{payload.get('action', 'published').title()} · {(release.get('name') or release.get('tag_name') or 'Release')[:65]}"
    if kind == "WatchEvent":
        return "STARRED", "Starred a public repository"
    if kind == "ForkEvent":
        return "FORKED", "Forked a public repository"
    return None


def render_activity(events: list[dict] | None, error: str | None) -> str:
    if events is None:
        return unavailable("Open Source Activity", error or "Activity source unavailable")
    rows = []
    for event in events:
        label = event_label(event)
        if not label:
            continue
        category, detail = label
        repo = (event.get("repo") or {}).get("name") or "GitHub"
        try:
            stamp = datetime.strptime(event["created_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%d %b")
        except (KeyError, ValueError):
            stamp = "DATE N/A"
        rows.append((category, detail, repo, stamp))
        if len(rows) == 5:
            break
    if not rows:
        return unavailable("Open Source Activity", "No supported recent public events returned by GitHub")
    body = []
    for i, (category, detail, repo, stamp) in enumerate(rows):
        y = 91 + i * 29
        row_fill = PANEL if i % 2 == 0 else "#121212"
        body.append(
            f'<rect x="48" y="{y-15}" width="1004" height="24" rx="7" fill="{row_fill}"/>'
            f'<text x="62" y="{y+1}" fill="{ORANGE}" font-size="10" font-weight="700" letter-spacing=".7" font-family="Arial">{esc(category)}</text>'
            f'<text x="190" y="{y+1}" fill="{TEXT}" font-size="12" font-family="Arial">{esc(detail[:82])}</text>'
            f'<text x="900" y="{y+1}" fill="{MUTED}" text-anchor="end" font-size="10" font-family="Arial">{esc(repo.split("/")[-1][:22])}</text>'
            f'<text x="1030" y="{y+1}" fill="#817a74" text-anchor="end" font-size="10" font-family="Arial">{stamp}</text>'
        )
    return shell("Open Source Activity", "RECENT PUBLIC GITHUB EVENTS · LATEST 5", "".join(body), 270)


def render_projects(projects: list[dict] | None, error: str | None) -> str:
    if projects is None:
        return unavailable("Featured Projects", error or "Repository metadata unavailable")
    if not projects:
        return unavailable("Featured Projects", "No selected public repositories were returned")
    cards = []
    for i, repo in enumerate(projects[:4]):
        x = 48 + (i % 2) * 510
        y = 83 + (i // 2) * 82
        language = repo.get("language") or "Multi-language"
        description = (repo.get("description") or repo["_profile_summary"]).strip()
        if len(description) > 76:
            description = description[:73].rstrip() + "..."
        stars = repo.get("stargazers_count", 0)
        href = esc(repo.get("html_url") or f"https://github.com/{USERNAME}/{repo['name']}")
        cards.append(
            f'<a href="{href}"><rect x="{x}" y="{y}" width="486" height="70" rx="12" fill="{PANEL}" stroke="{BORDER}"/>'
            f'<text x="{x+16}" y="{y+20}" fill="{ORANGE}" font-size="9" letter-spacing="1" font-family="Arial">{esc(repo["_profile_kind"])}</text>'
            f'<text x="{x+16}" y="{y+42}" fill="{TEXT}" font-size="17" font-weight="700" font-family="Arial">{esc(repo["name"])}</text>'
            f'<text x="{x+16}" y="{y+58}" fill="{MUTED}" font-size="10" font-family="Arial">{esc(description)}</text>'
            f'<text x="{x+462}" y="{y+22}" fill="{TEXT}" text-anchor="end" font-size="10" font-family="Arial">★ {stars}</text>'
            f'<text x="{x+462}" y="{y+43}" fill="#aaa39d" text-anchor="end" font-size="10" font-family="Arial">{esc(language[:16])}</text></a>'
        )
    return shell("Featured Projects", "SELECTED PUBLIC REPOSITORIES · LIVE METADATA", "".join(cards), 270)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    data, error = load_data()
    events, activity_error = load_activity()
    featured, featured_error = load_featured_projects()
    cards = {
        "overview.svg": render_overview(data) if data else unavailable("AP / Builder Overview", error or "Unknown error"),
        "stats.svg": render_stats(data) if data else unavailable("Contribution & Repository Metrics", error or "Unknown error"),
        "languages.svg": render_languages(data) if data else unavailable("Language Footprint", error or "Unknown error"),
        "contributions.svg": render_contributions(data) if data else unavailable("Contribution Universe", error or "Unknown error"),
        "activity.svg": render_activity(events, activity_error),
        "projects.svg": render_projects(featured, featured_error),
    }
    for filename, content in cards.items():
        (OUT / filename).write_text(content + "\n", encoding="utf-8")
    print(f"Rendered {len(cards)} profile cards; source={'GitHub GraphQL' if data else 'unavailable'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
