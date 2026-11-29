# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fetch GitHub stats, render assets/stats.svg, and generate README.md from a template.

Runs with zero installed dependencies: `uv run scripts/update_profile.py`.
Configured by environment variables listed in CLAUDE.md.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from string import Template
from zoneinfo import ZoneInfo

REPO_ROOT = Path(__file__).resolve().parent.parent
API_BASE = "https://api.github.com"
PROFILE_TIME_ZONE = ZoneInfo("America/Chicago")

USERNAME = os.environ.get("GITHUB_USERNAME", "KedoKudo")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ORG_NAMES = [o.strip() for o in os.environ.get("ORG_NAMES", "").split(",") if o.strip()]
ORG_REPO_FILTER = os.environ.get("ORG_REPO_FILTER", "contributed").lower()
ORG_REPO_LIMIT = int(os.environ.get("ORG_REPO_LIMIT", "0") or 0)
INCLUDE_FORKS = os.environ.get("INCLUDE_FORKS", "false").lower() == "true"
EXCLUDED_LANGUAGES = {
    lang.strip().lower()
    for lang in os.environ.get("EXCLUDED_LANGUAGES", "Makefile,Jupyter Notebook").split(",")
    if lang.strip()
}
LANGUAGE_MODE = os.environ.get("LANGUAGE_MODE", "primary").lower()
LANGUAGE_REPO_LIMIT = int(os.environ.get("LANGUAGE_REPO_LIMIT", "120") or 120)
TOP_LANGUAGES_LIMIT = max(1, int(os.environ.get("TOP_LANGUAGES_LIMIT", "6") or 6))


def request_json(url: str):
    headers = {
        "User-Agent": "kedokudo-profile-automation",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch_paginated(url: str) -> list[dict]:
    items: list[dict] = []
    page = 1
    while True:
        sep = "&" if "?" in url else "?"
        batch = request_json(f"{url}{sep}per_page=100&page={page}")
        if not isinstance(batch, list) or not batch:
            return items
        items.extend(batch)
        if len(batch) < 100:
            return items
        page += 1


def is_contributor(full_name: str) -> bool:
    target = USERNAME.lower()
    for page in range(1, 25):
        try:
            contributors = request_json(
                f"{API_BASE}/repos/{full_name}/contributors?per_page=100&page={page}"
            )
        except urllib.error.HTTPError:
            return False
        if not isinstance(contributors, list) or not contributors:
            return False
        if any((c.get("login") or "").lower() == target for c in contributors):
            return True
        if len(contributors) < 100:
            return False
    return False


def collect_org_repos() -> list[dict]:
    repos: list[dict] = []
    for org in ORG_NAMES:
        repos.extend(fetch_paginated(f"{API_BASE}/orgs/{org}/repos?type=public"))
    if ORG_REPO_FILTER != "all":
        filtered = []
        for repo in repos:
            if repo.get("full_name") and is_contributor(repo["full_name"]):
                filtered.append(repo)
            if ORG_REPO_LIMIT and len(filtered) >= ORG_REPO_LIMIT:
                break
        repos = filtered
    if ORG_REPO_LIMIT:
        repos = repos[:ORG_REPO_LIMIT]
    return repos


def merge_repos(primary: list[dict], extra: list[dict]) -> list[dict]:
    by_name: dict[str, dict] = {}
    for repo in primary + extra:
        full_name = repo.get("full_name")
        if full_name and full_name not in by_name:
            by_name[full_name] = repo
    return list(by_name.values())


def summarize_languages(repos: list[dict]) -> dict:
    if LANGUAGE_MODE == "bytes":
        return summarize_languages_by_bytes(repos)
    return summarize_languages_by_primary(repos)


def summarize_languages_by_primary(repos: list[dict]) -> dict:
    counts: dict[str, int] = {}
    for repo in repos:
        lang = repo.get("language")
        if lang and lang.lower() not in EXCLUDED_LANGUAGES:
            counts[lang] = counts.get(lang, 0) + 1
    return build_language_entries(counts, sampled=len(repos))


def summarize_languages_by_bytes(repos: list[dict]) -> dict:
    repos = sorted(repos, key=lambda r: r.get("pushed_at") or "", reverse=True)
    if LANGUAGE_REPO_LIMIT:
        repos = repos[:LANGUAGE_REPO_LIMIT]

    counts: dict[str, int] = {}

    def fetch_languages(repo: dict) -> dict:
        try:
            return request_json(f"{API_BASE}/repos/{repo['full_name']}/languages")
        except (urllib.error.URLError, KeyError) as err:
            print(f"Skipping {repo.get('full_name')} language stats: {err}", file=sys.stderr)
            return {}

    with ThreadPoolExecutor(max_workers=8) as pool:
        for lang_map in pool.map(fetch_languages, repos):
            for lang, nbytes in lang_map.items():
                if lang.lower() not in EXCLUDED_LANGUAGES:
                    counts[lang] = counts.get(lang, 0) + nbytes

    return build_language_entries(counts, sampled=len(repos))


def build_language_entries(counts: dict[str, int], sampled: int) -> dict:
    total = sum(counts.values())
    entries = [
        {
            "language": lang,
            "bytes": weight,
            "percent": round(weight / total * 100, 1) if total else 0,
        }
        for lang, weight in sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
    ][:TOP_LANGUAGES_LIMIT]
    text = (
        ", ".join(f"{e['language']} ({e['percent']:g}%)" for e in entries)
        if entries
        else "Not enough public repositories to determine top languages."
    )
    return {"topLanguages": entries, "topLanguagesText": text, "languageSampledRepos": sampled}


def fetch_stats() -> dict:
    user = request_json(f"{API_BASE}/users/{USERNAME}")
    user_repos = fetch_paginated(f"{API_BASE}/users/{USERNAME}/repos")
    org_repos = collect_org_repos() if ORG_NAMES else []
    tracked = merge_repos(user_repos, org_repos)
    if not INCLUDE_FORKS:
        tracked = [r for r in tracked if not r.get("fork")]
    languages = summarize_languages(tracked)
    return {
        "username": USERNAME,
        "generatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "followers": user["followers"],
        "following": user["following"],
        "publicRepos": user["public_repos"],
        "trackedRepos": len(tracked),
        "totalStars": sum(r.get("stargazers_count") or 0 for r in tracked),
        **languages,
        "orgsIncluded": ORG_NAMES,
        "orgRepoFilter": ORG_REPO_FILTER,
    }


def load_stats() -> dict:
    source = os.environ.get("STATS_SOURCE_FILE")
    if source:
        stats = json.loads(Path(source).read_text())
        stats.setdefault("generatedAt", datetime.now(timezone.utc).isoformat())
        stats.setdefault("trackedRepos", stats.get("publicRepos"))
        return stats
    return fetch_stats()


# GitHub linguist colors for the language bar; unknown languages fall back to a palette.
LANG_COLORS = {
    "python": "#3572A5",
    "c++": "#f34b7d",
    "c": "#555555",
    "html": "#e34c26",
    "css": "#563d7c",
    "rust": "#dea584",
    "go": "#00ADD8",
    "typescript": "#3178c6",
    "javascript": "#f1e05a",
    "jupyter notebook": "#DA5B0B",
    "igor pro": "#0000cc",
    "shell": "#89e051",
    "cmake": "#DA3434",
    "fortran": "#4d41b1",
    "java": "#b07219",
    "matlab": "#e16737",
}
FALLBACK_COLORS = ["#58a6ff", "#2ea043", "#d29922", "#db61a2", "#f78166", "#8b949e"]


def build_svg(stats: dict) -> str:
    from html import escape

    width, height, padding = 720, 222, 28
    inner = width - padding * 2

    generated = datetime.fromisoformat(stats["generatedAt"].replace("Z", "+00:00"))
    title_date = generated.astimezone(PROFILE_TIME_ZONE).strftime("%b %-d, %Y")

    tiles = [
        (f"{stats['totalStars']:,}", "Stars"),
        (f"{stats['followers']:,}", "Followers"),
        (f"{stats.get('trackedRepos') or stats['publicRepos']:,}", "Repositories"),
    ]
    tile_w = inner / len(tiles)
    tiles_svg = "\n".join(
        f'<g class="fade" style="animation-delay: {0.1 + i * 0.1:.1f}s">'
        f'<text x="{padding + i * tile_w:.0f}" y="100" class="number">{value}</text>'
        f'<text x="{padding + i * tile_w:.0f}" y="121" class="label">{label}</text></g>'
        for i, (value, label) in enumerate(tiles)
    )

    # Each language is named with its share in text; the dot is decorative.
    legend = []
    for i, lang in enumerate(stats.get("topLanguages", [])):
        color = LANG_COLORS.get(lang["language"].lower(), FALLBACK_COLORS[i % len(FALLBACK_COLORS)])
        col, row = i % 3, i // 3
        lx = padding + col * (inner / 3)
        ly = 182 + row * 24
        legend.append(
            f'<g class="fade" style="animation-delay: {0.4 + i * 0.05:.2f}s">'
            f'<circle cx="{lx + 5:.0f}" cy="{ly - 4}" r="5" fill="{color}" />'
            f'<text x="{lx + 16:.0f}" y="{ly}" class="legend">'
            f'{escape(lang["language"])} <tspan class="label">{lang["percent"]:g}%</tspan></text></g>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" role="img"
     aria-label="GitHub stats for {stats.get('username', USERNAME)}" xmlns="http://www.w3.org/2000/svg">
  <style>
    svg {{ font-family: -apple-system, 'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif; }}
    .card   {{ fill: #ffffff; stroke: #d0d7de; }}
    .title  {{ font-size: 17px; font-weight: 700; fill: #1f2328; }}
    .date   {{ font-size: 12px; fill: #656d76; }}
    .number {{ font-size: 27px; font-weight: 800; fill: #1f2328; }}
    .label  {{ font-size: 12px; fill: #656d76; }}
    .section {{ font-size: 12px; font-weight: 600; fill: #656d76; letter-spacing: .5px; }}
    .legend {{ font-size: 12.5px; font-weight: 600; fill: #1f2328; }}
    @media (prefers-color-scheme: dark) {{
      .card   {{ fill: #0d1117; stroke: #30363d; }}
      .title, .number, .legend {{ fill: #f0f6fc; }}
      .date, .label, .section {{ fill: #8b949e; }}
    }}
    .fade {{ opacity: 0; animation: fadeIn .6s ease-in-out forwards; }}
    @keyframes fadeIn {{ to {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .fade {{ animation: none; opacity: 1; }}
    }}
  </style>
  <rect class="card" x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="14" stroke-width="1" />
  <g class="fade">
    <text x="{padding}" y="48" class="title">{stats.get('username', USERNAME)} · GitHub Snapshot</text>
    <text x="{width - padding}" y="48" text-anchor="end" class="date">{title_date}</text>
  </g>
  {tiles_svg}
  <text x="{padding}" y="156" class="section fade" style="animation-delay: .3s">TOP LANGUAGES</text>
  {''.join(legend)}
</svg>"""


def format_timestamp(value: str | datetime) -> str:
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))
    local = value.astimezone(PROFILE_TIME_ZONE)
    return local.strftime("%A, %B %-d, %Y at %-I:%M %p %Z")


HIGHLIGHT_STAMP = re.compile(r"^<!-- updated: (\d{4}-\d{2}-\d{2}) -->\n?")


def load_ai_highlight() -> tuple[str, str]:
    """Return the highlight bullets and the date suffix for its credit line.

    The suffix is empty when `data/highlight.md` carries no `updated:` stamp.
    """
    highlight_path = REPO_ROOT / "data" / "highlight.md"
    text = highlight_path.read_text().strip() if highlight_path.exists() else ""
    stamp = HIGHLIGHT_STAMP.match(text)
    if stamp:
        text = text[stamp.end():].strip()
    if not text:
        return (
            "- Neutron data reduction workflows, agentic AI for scientific computing, "
            "and whatever my commit history says I should be doing.",
            "",
        )
    if not stamp:
        return text, ""
    updated = datetime.strptime(stamp.group(1), "%Y-%m-%d")
    return text, f", updated {updated.strftime('%B %-d, %Y')}"


def render_readme(stats: dict) -> None:
    template = Template((REPO_ROOT / "templates" / "README.md.tmpl").read_text())
    highlight, highlight_date = load_ai_highlight()
    readme = template.substitute(
        ai_highlight=highlight,
        ai_highlight_date=highlight_date,
        stats_generated_at=format_timestamp(stats["generatedAt"]),
        stats_followers=f"{stats['followers']:,}",
        stats_tracked_repos=f"{stats.get('trackedRepos') or stats['publicRepos']:,}",
        stats_total_stars=f"{stats['totalStars']:,}",
        stats_top_languages=stats["topLanguagesText"],
    )
    (REPO_ROOT / "README.md").write_text(readme)


def main() -> None:
    stats = load_stats()

    (REPO_ROOT / "data").mkdir(exist_ok=True)
    (REPO_ROOT / "assets").mkdir(exist_ok=True)
    (REPO_ROOT / "data" / "stats.json").write_text(json.dumps(stats, indent=2) + "\n")
    (REPO_ROOT / "assets" / "stats.svg").write_text(build_svg(stats))
    render_readme(stats)
    print("Profile README, stats.json, and stats.svg updated.")


if __name__ == "__main__":
    main()
