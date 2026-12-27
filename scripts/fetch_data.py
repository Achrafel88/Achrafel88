#!/usr/bin/env python3
"""Refresh data/github.json from the GitHub GraphQL API. Standard library only.

Needs GITHUB_TOKEN. The token GitHub Actions provides is enough: everything read here is public.
The file is rewritten only when a number changes, so quiet days produce no commit.
"""
import json
import os
import sys
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "data/github.json"
# These repositories have third-party libraries committed, which would drown out real code.
# Remove a name once its libraries are gone from the repository.
SKIP_LANGUAGES = {"app-ispits"}
QUERY = """
query($login: String!, $after: String) {
  user(login: $login) {
    login
    contributionsCollection { contributionCalendar {
      totalContributions weeks { contributionDays { date contributionCount } } } }
    all: repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    repositories(first: 100, after: $after, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
      pageInfo { hasNextPage endCursor }
      nodes { name languages(first: 30) { edges { size node { name } } } }
    }
  }
}"""


def ask(login, after, token):
    body = json.dumps({"query": QUERY, "variables": {"login": login, "after": after}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", body, {
        "Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-forge"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if out.get("errors") or not (out.get("data") or {}).get("user"):
        sys.exit(f"GitHub API error: {out.get('errors') or 'user not found'}")
    return out["data"]["user"]


def collect(login, token, ask=ask):
    langs, after = Counter(), None
    while True:
        u = ask(login, after, token)
        for repo in u["repositories"]["nodes"]:
            if repo["name"] in SKIP_LANGUAGES:
                continue
            for e in repo["languages"]["edges"]:
                langs[e["node"]["name"]] += e["size"]
        page = u["repositories"]["pageInfo"]
        if not page["hasNextPage"]:
            break
        after = page["endCursor"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    return {
        "login": u["login"],
        "as_of": date.today().isoformat(),
        "public_repos": u["all"]["totalCount"],
        "contributions": {
            "total": cal["totalContributions"], "from": days[0]["date"], "to": days[-1]["date"],
            "days": {d["date"]: d["contributionCount"] for d in days if d["contributionCount"]},
        },
        "languages": dict(langs.most_common()),
    }


def fingerprint(d):
    return d["public_repos"], d["contributions"]["days"], d["languages"]


def main():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN first.")
    old = json.loads(FILE.read_text())
    new = collect(os.environ.get("PROFILE_LOGIN") or old["login"], token)
    if fingerprint(new) == fingerprint(old):
        print("Nothing changed.")
        return
    FILE.write_text(json.dumps(new, indent=2) + "\n")
    print(f"{new['contributions']['total']} contributions, {new['public_repos']} repositories.")


if __name__ == "__main__":
    main()
